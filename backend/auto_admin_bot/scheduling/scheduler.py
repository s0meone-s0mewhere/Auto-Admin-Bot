from auto_admin_bot.settings import Settings
from auto_admin_bot.db import Bot, Task, DatabaseManager
from auto_admin_bot.bot import send_post_to_channel
from concurrent.futures import ProcessPoolExecutor
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, exc
from sqlalchemy.orm import selectinload
import datetime
import asyncio

engine = DatabaseManager().engine
datetime.datetime.now().date()

class SchedulerMeta(type):
    _instances = {}

    def __new__(cls, name, bases, namespace):
        if name not in cls._instances.keys():
            instance = super().__new__(cls, name, bases, namespace)
            cls._instances[name] = instance
        return cls._instances[name]

class Scheduler(metaclass=SchedulerMeta):
    async def start_scheduler(self):
        while True:
            print("scheduler is working")
            # async with AsyncSession(bind=engine) as session:
            #     tasks_req = await session.scalars(select(Task).options(selectinload(Task.bots).selectinload(Bot.tracked_channels))) # where(Task.execution_time < datetime.datetime.now().astimezone(datetime.timezone.utc).time(), Task.last_execution_date < datetime.datetime.now().astimezone(datetime.timezone.utc).date())
            #     tasks = tasks_req.unique().all()

            #     for task in tasks:
            #         print(task.bots)
            #         for bot in task.bots:
            #             bot: Bot
            #             if bot.administrated_channel_id:
            #                 print("writing post")
            #                 post = await bot.write_post()
            #                 print(post)
            #                 if post:
            #                     await send_post_to_channel(channel_id=bot.administrated_channel_id, text=post)
            #             session.add(bot)
                    
            #     await session.commit()


            await asyncio.sleep(15)


