from auto_admin_bot.settings import Settings
from auto_admin_bot.db import Bot, Task, DatabaseManager
from auto_admin_bot.bot import send_post_to_channel
from concurrent.futures import ProcessPoolExecutor
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, exc
from sqlalchemy.orm import selectinload
import datetime
import asyncio

engine = DatabaseManager().create_pg_engine()

async def main():
    async with AsyncSession(bind=engine) as session:
        tasks_req = await session.scalars(select(Task).options(selectinload(Task.bots).selectinload(Bot.tracked_channels))) # where(Task.execution_time < datetime.datetime.now().astimezone(datetime.timezone.utc).time(), Task.last_execution_date < datetime.datetime.now().astimezone(datetime.timezone.utc).date())
        tasks = tasks_req.unique().all()

        for task in tasks:
            print(task.bots)
            for bot in task.bots:
                bot: Bot
                if bot.administrated_channel_id:
                    print("writing post")
                    post = await bot.write_post()
                    print(post)
                    if post:
                        await send_post_to_channel(channel_id=bot.administrated_channel_id, text=post)
                session.add(bot)
            
        await session.commit()

if __name__ == "__main__":
    asyncio.run(main)