from fastapi import APIRouter
from fastapi.responses import JSONResponse
from auto_admin_bot.db import *

router = APIRouter(
    prefix="/subscriptions",
)

@router.get("/")
async def check_tg_channel():
    return JSONResponse(content={i.name: i.value for i in TypeOfSubscriptions})
