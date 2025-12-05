from fastapi import Request, Depends, HTTPException, status, APIRouter, Cookie, Body, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, exc
from sqlalchemy.orm import selectinload
from typing import Annotated
from auto_admin_bot.db import *
from auto_admin_bot.settings import *
from auto_admin_bot.additional_exceptions import *
from .auth import get_current_user
from .pydantic_models import BotData, TrackedChannelData
from .utils import get_session
import json

engine = DatabaseManager().engine

router = APIRouter(
    prefix=f"/bot",
    tags=["manage_bots"],
    responses={404: {"description": "Not found"}},
)

async def tracked_channels_processing(session, tracked_channels: list[TrackedChannelData], max_count):
    unique_names = [channel.channel_unique_name for channel in tracked_channels]
    already_exist_tracked_channels = (await session.scalars(select(TrackedChannel).where(TrackedChannel.channel_unique_name.in_(unique_names)))).unique().all()
    already_exist_tracked_channels_urls = [channel.channel_unique_name for channel in already_exist_tracked_channels]
    new_tracked_channels = [TrackedChannel(channel_unique_name=channel.channel_unique_name) for channel in tracked_channels if channel.channel_unique_name not in already_exist_tracked_channels_urls]
    all_tracked_channels = already_exist_tracked_channels + new_tracked_channels
    if len(all_tracked_channels) > max_count:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"too many tracked channels. Your limit is {max_count}")

    session.add_all(new_tracked_channels)
    return already_exist_tracked_channels + new_tracked_channels


async def tasks_processing(session, data: BotData):
    timestamps = [task.execution_time for task in data.tasks]
    already_exist_tasks = (await session.scalars(select(Task).where(Task.execution_time.in_(timestamps)))).unique().all()
    already_exist_tasks_execution_time = [task.execution_time for task in already_exist_tasks]
    new_tasks = [Task(execution_time=timestamp) for timestamp in timestamps if timestamp not in already_exist_tasks_execution_time]
    return already_exist_tasks + new_tasks



async def get_bot(id, user, session):
    bot = await session.get(Bot, id, options=[selectinload(Bot.user), selectinload(Bot.tracked_channels), selectinload(Bot.tasks)])
    if bot is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"bot id is wrong. There's no bot with id {id}")

    if bot.user.id != user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="the bot is not yours")
    return bot
    
@router.get("/all")
async def all_bots(user: Annotated[User, Depends(get_current_user)]):
    async with AsyncSession(engine) as session:
        stmt = (
            select(Bot)
            .where(Bot.user_id == user.id)
            .options(
                selectinload(Bot.tasks),
                selectinload(Bot.tracked_channels)
            )
        )
        result = await session.execute(stmt)
        bots = result.scalars().all()
        for bot in bots:
            print(bot.data)
        bots_data = [bot.data for bot in bots]
        return JSONResponse(bots_data)

@router.post("/create")
async def create_bot(data: Annotated[BotData, Body()], user: Annotated[User, Depends(get_current_user)], session: Annotated[AsyncSession, Depends(get_session)]):
    tracked_channels = await tracked_channels_processing(session, data.tracked_channels, user.max_bot_channels)

    try: 
        bot = Bot(is_active=data.is_active, settings=data.settings, user=user, administrated_channel_name=data.administrated_channel_name, tracked_channels=tracked_channels)
    except NotAnAdminException:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="this bot is not an admin in administered channel")
    except TooMuchTrackedChannels as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except TooMuchTasks as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
    if data.tasks:
        all_tasks = await tasks_processing(session, bot, data)
        bot.tasks = all_tasks 
        session.add_all(all_tasks)

    session.add(bot)
    
    try:
        await session.commit()
    except exc.IntegrityError as e:
        await session.rollback()
        raise HTTPException(detail=f"Received not unique values for unique fields.", status_code=status.HTTP_400_BAD_REQUEST)



@router.post("/delete")
async def delete_bot(user: Annotated[User, Depends(get_current_user)], id: Annotated[int, Query()], session: Annotated[AsyncSession, Depends(get_session)]):
    bot = await get_bot(id, user, session)
    await session.delete(bot)
    await session.commit()
    return JSONResponse("Bot deleted")
    

@router.post("/update")
async def update_bot(user: Annotated[User, Depends(get_current_user)], id: Annotated[int, Query()], data: Annotated[BotData, Body()], session: Annotated[AsyncSession, Depends(get_session)]):
        bot: Bot = await get_bot(id, user, session)
    
        if data.tracked_channels is not None:
            tracked_channels = await tracked_channels_processing(session, data.tracked_channels, user.max_bot_channels)
            bot.tracked_channels = tracked_channels
        
        if data.tasks is not None:
            bot.tasks.clear()
            new_tasks = await tasks_processing(session, bot, data)
            session.add_all(new_tasks)

        update_data = data.model_dump(exclude_unset=True, exclude={"tracked_channels", "tasks"})
        for field, value in update_data.items():
            try: 
                setattr(bot, field, value)
            except NotAnAdminException:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="this bot is not an admin in administered channel")
        
        response = JSONResponse(bot.data)

        try:
            await session.commit()
        except exc.IntegrityError as e:
            await session.rollback()
            raise HTTPException(400, detail="Integrity error: " + str(e))
        
        return response
    
@router.post("pay")
async def pay():
    pass


