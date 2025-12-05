from auto_admin_bot.copy_detection import get_posts
from auto_admin_bot.tg_parser import TGPost
import pytest

@pytest.mark.asyncio
async def test_get_posts():
    new_posts = open
    res = await get_posts()