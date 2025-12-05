from .main import bot
from typing import Any
from . import texts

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
    return texts.too_much_bots_message

@message_sender
async def send_too_much_tasks_message(user_id: int) -> str:
    return texts.too_much_tasks_message

@message_sender
async def send_too_much_tracked_channels_message(user_id: int) -> str:
    return texts.too_much_tracked_channels_message