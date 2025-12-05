from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.responses import JSONResponse
from typing import Annotated
from auto_admin_bot.db import *
from auto_admin_bot.bot import bot
from aiogram.types.chat_full_info import ChatFullInfo
from .auth import get_current_user
import re



router = APIRouter(
    prefix="/check-tg-channel",
    tags=["check tg channel"],
)

@router.get("/")
async def check_tg_channel(user: Annotated[User, Depends(get_current_user)], name: str):
    try: 
        re.search(r"^(?:(?:https?://)?t\.me/|@)?([A-z0-9_+]+)$", name).group(1)
    except AttributeError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="wrong channel name")
    try: 
        chat: ChatFullInfo = await bot.get_chat(f"@{name}")
        if chat and chat.type == "channel":
            return JSONResponse(status_code=status.HTTP_200_OK, content="channel found")
    except:
        return JSONResponse(status_code=status.HTTP_200_OK, content="channel not found")
