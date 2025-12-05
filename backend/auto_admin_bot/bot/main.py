import asyncio
import logging
import sys
from os import getenv
import aiogram
from aiogram import Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.exceptions import TelegramBadRequest
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.types import Message, ChatMemberUpdated
from aiogram.filters.chat_member_updated import ChatMemberUpdatedFilter, JOIN_TRANSITION
from .middlewares import *
from .payments import router as payments_router
from auto_admin_bot.settings import Settings
from auto_admin_bot.db import Bot
from . import texts


bot = aiogram.Bot(token=Settings().TG_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(bot=bot)

@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!")


@dp.my_chat_member(
    ChatMemberUpdatedFilter(
        member_status_changed=JOIN_TRANSITION
    )
)
async def on_chat_member_update(chat_member: ChatMemberUpdated):
    channel_id = chat_member.chat.id
    channel_name = chat_member.chat.username
    print(f"Bot added to channel: {channel_id}, {channel_name}")
    await Bot.set_channel_id_by_channel_name(channel_name, channel_id)

async def send_post_to_channel(channel_id, text):
    await bot.send_message(chat_id=channel_id, text=text, parse_mode=ParseMode.MARKDOWN)

def message_sender(func):
    async def wrapper(user_id: int, *args: Any, **kwargs: Any) -> None:
        try:
            text = await func(user_id, *args, **kwargs)
            await bot.send_message(chat_id=user_id, text=text)
        except Exception as e:
            print(f"Ошибка при отправке сообщения: {e}")
    return wrapper

@message_sender
async def send_too_much_bots_message(user_id: int) -> str:
    return texts.too_much_bots_messages

@message_sender
async def send_success_payment_message(user_id, id):
    return f"{texts.success_payment_message}\n ID транзакции: {id}"


async def start_bot():
    logging.info("Starting bot setup...")
    dp.message.outer_middleware(CancelMiddleware())
    dp.message.outer_middleware(AntiSpamMessageMiddlware())
    dp.callback_query.outer_middleware(AntiSpamCallbackQueryMiddleware())
    dp.include_router(payments_router)
    await bot.set_webhook(url=Settings().webhook_url, allowed_updates=dp.resolve_used_update_types(), drop_pending_updates=True, secret_token=Settings().TG_WEBHOOK_TOKEN)

async def stop_bot():
    logging.info("Stopping bot")
    