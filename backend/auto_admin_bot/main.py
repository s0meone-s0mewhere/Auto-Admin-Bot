from aiohttp.client import ClientSession
import asyncio
from auto_admin_bot.bot import bot, start_bot, stop_bot, dp
from auto_admin_bot import db
from auto_admin_bot import tg_parser
from auto_admin_bot import api_modules
from auto_admin_bot import scheduling
from auto_admin_bot.settings import Settings
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Query, status, HTTPException, Header, Response
from fastapi.responses import JSONResponse
from aiogram.types import Update
from typing import Annotated


# logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s %(levelname)s %(message)s")

sleep_time = 5

@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Starting bot setup...")
    logging.info(f"sleeping for {sleep_time}...")
    await asyncio.sleep(sleep_time)
    # await Settings().startup()
    # await init_models_and_db()
    await db.main()
    await start_bot()
    # asyncio.create_task(scheduling.Scheduler().start_scheduler())
    yield
    logging.info("Shutting down bot...")
    await bot.delete_webhook()
    await stop_bot()
    logging.info("Webhook deleted")

app = FastAPI(lifespan=lifespan, root_path="/api")

app.include_router(api_modules.bot_managing_router)
app.include_router(api_modules.auth_router)
app.include_router(api_modules.user_rouer)
app.include_router(api_modules.get_channel_router)
app.include_router(api_modules.subscriptions_router)
app.include_router(api_modules.payments_router)


@app.post("/webhook")
async def webhook(request: Request, x_telegram_bot_api_secret_token: Annotated[str, Header()]) -> None:
    if x_telegram_bot_api_secret_token != Settings().TG_WEBHOOK_TOKEN:
        logging.warning("Receieved a webhook with wrong token")
        raise HTTPException(status.HTTP_403_FORBIDDEN)
    update = Update.model_validate(await request.json(), context={"bot": bot})
    print(await request.json())
    await dp.feed_update(bot, update)

@app.get("/test")
async def test():
    return Response(status_code=status.HTTP_200_OK)