from auto_admin_bot.bot import bot
from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.responses import JSONResponse
from typing import Annotated
from auto_admin_bot.db import *
from auto_admin_bot.bot import bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.types import Message, LabeledPrice, PreCheckoutQuery, InlineKeyboardMarkup
import datetime
from .auth import get_current_user
import re
import json

router = APIRouter(
    prefix="/payments",
)

def subscription_level_processing(subscription: str):
    try:
        return TypeOfSubscriptions[subscription]
    except KeyError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="no such type of subscription")



@router.get("/get-invoice-link")
async def check_tg_channel(user: Annotated[User, Depends(get_current_user)], subscription: Annotated[TypeOfSubscriptions, Depends(subscription_level_processing)]):
    surcharge = user.calculate_surcharge(subscription)
    price = max(1, surcharge)
    exp_date = user.calculate_exp_date(subscription, surcharge)

    invoice_link = await bot.create_invoice_link(
        title=f"Оплата подписки",
        description=f"Оплата подписки {subscription.name}",
        prices=[LabeledPrice(label="XTR", amount=price)],
        payload=json.dumps({"surchrage": surcharge, "exp_date": exp_date.isoformat(), "subscription_type": subscription.name, "user_id": user.id}),
        currency="XTR",
    )

    return invoice_link

@router.get("/price-info")
async def check_tg_channel(user: Annotated[User, Depends(get_current_user)], subscription: Annotated[TypeOfSubscriptions, Depends(subscription_level_processing)]):
    surcharge = user.calculate_surcharge(subscription)
    price = max(1, surcharge)
    exp_date = user.calculate_exp_date(subscription, surcharge).isoformat()
    return JSONResponse({"surcharge": surcharge, "price": price, "exp_date": exp_date})