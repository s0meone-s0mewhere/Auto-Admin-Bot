import pytest
import sys
from httpx import AsyncClient, ASGITransport
from auto_admin_bot import settings
from auto_admin_bot.main import app
from auto_admin_bot.db import *
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

import json


@pytest.mark.asyncio
async def test_auth_correct_user(async_test_app):
        response = await async_test_app.post("/token/", json={"username": "s0meone_s0mewhere", "tg_id": "636531267"})
        print(response.text)
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_auth_wrong_user(async_test_app):
        response = await async_test_app.post("/token/", json={"username": "s0meone_s0mewhere", "tg_id": "6365312671"})
        assert response.status_code == 200
        assert response.json == {"detail": "no user found"}