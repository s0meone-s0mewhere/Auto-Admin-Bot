from fastapi import Request, Depends, HTTPException, status, APIRouter, Cookie, Body, Query, Form
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, exc
from sqlalchemy.orm import selectinload
from typing import Annotated
from auto_admin_bot.db import *
from auto_admin_bot.settings import *
from .auth import get_current_user, get_init_data
from .pydantic_models import BotData, TrackedChannelData
from .utils import get_session
import json
from aiogram.utils.web_app import WebAppInitData, WebAppUser


router = APIRouter(
    prefix="/user",
    tags=["user"],
    responses={404: {"description": "Not found"}},
)

@router.get("/info")
async def info(user: Annotated[User, Depends(get_current_user)]):
    return JSONResponse(content=user.data)

@router.post("/create")
async def create(init_data: Annotated[WebAppInitData, Depends(get_init_data)], session: Annotated[AsyncSession, Depends(get_session)]):
    print("first name ", init_data.user.first_name)
    user = User(name=init_data.user.first_name, lastname=init_data.user.last_name, user_id=init_data.user.id, username=init_data.user.username)
    session.add(user)
    response = JSONResponse(content=user.data, status_code=status.HTTP_201_CREATED)
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user already exists")
    return response
