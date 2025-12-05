from aiogram import F, Router, Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.types import Message, LabeledPrice, PreCheckoutQuery, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from . import texts
from auto_admin_bot import db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import json
import datetime

router = Router()
engine = db.DatabaseManager().engine


@router.message(Command("refund"))
async def cmd_refund(message: Message, bot: Bot, command: CommandObject,):
    transaction_id = command.args
    text = "Пожалуйста, введите команду <code>/refund КОД</code>, где КОД – айди транзакции. Его можно увидеть после выполнения платежа, а также в разделе \"Звёзды\" в приложении Telegram."
    if transaction_id is None:
        await message.answer(text)
        return
    try:
        await bot.refund_star_payment(user_id=message.from_user.id, telegram_payment_charge_id=transaction_id)
        await message.answer("Возврат произведён успешно. Потраченные звёзды уже вернулись на ваш счёт в Telegram.")
    except TelegramBadRequest as error:
        if "CHARGE_NOT_FOUND" in error.message:
            text = "Такой код покупки не найден. Пожалуйста, проверьте вводимые данные и повторите ещё раз. Учтите, что можно вернуть звёзды только за те транзакции, что сделаны в этом боте"
        elif "CHARGE_ALREADY_REFUNDED" in error.message:
            text = "За эту покупку уже ранее был произведён возврат средств."

        await message.answer(text)
        return

@router.pre_checkout_query()
async def on_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def on_successful_payment(message: Message, bot: Bot): # Добавляем bot в аргументы (aiogram внедрит зависимость)
    payload = json.loads(message.successful_payment.invoice_payload)
    try:
        subscription = db.TypeOfSubscriptions[payload["subscription_type"]]
    except KeyError:
        print("No such subscription")
        return
    
    async with AsyncSession(engine) as session:
        user = await db.get_user_by_tg_id(int(message.from_user.id), session)
        if not user:
            print("Пользователь не найден")
            return 

        async with AsyncSession(engine) as session:
            stmt = (select(db.User).options(selectinload(db.User.bots).selectinload(db.Bot.tracked_channels)).where(db.User.user_id == message.from_user.id)
)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                print("Пользователь не найден")
                return
            
            was_reset = user.update_subscription(
                new_level=subscription,
                exp_date=datetime.datetime.fromisoformat(payload["exp_date"])
            )
            await session.commit()
        
        print(f"Получен новый донат! {message.successful_payment.total_amount}, {message.from_user.id}, {message.from_user.username}")
        
        await message.answer(texts.success_payment_message(message.successful_payment.telegram_payment_charge_id), parse_mode="MarkdownV2")


        if was_reset:
            alert_text = (
                "⚠️ <b>Внимание!</b>\n\n"
                "Параметры вашей новой подписки строже текущих настроек (количество ботов или каналов превышает лимит).\n"
                "Чтобы избежать ошибок, <b>все ваши боты были приостановлены</b>.\n\n"
                "Пожалуйста, перейдите в настройки, удалите лишних ботов/каналы и активируйте нужных вручную."
            )
            # Используем HTML или Markdown в зависимости от настроек вашего бота
            await message.answer(alert_text)
