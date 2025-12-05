import pytest
import sys
from fastapi.testclient import TestClient
from tests.conftest import db_session
from auto_admin_bot import settings
from auto_admin_bot import db
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from auto_admin_bot.db import *
import json

@pytest.mark.asyncio
async def test_bot_create(db_session, async_test_app):
    token = await async_test_app.post("/token/", json={"username": "s0meone_s0mewhere", "tg_id": "636531267"})
    
    data = {
        "is_active": True,
        "administrated_channel_name": "t.me/example_tracked_channel",
        "settings": {"setting1": "value1"},
        "tracked_channels": [
            {"channel_unique_name": "t.me/example1"},
            {"channel_unique_name": "https://t.me/t3st_chnnl"},
            {"channel_unique_name": "@example2"}
        ]
    }

    # Отправляем запрос
    response = await async_test_app.post(
        "/bot/create-bot",
        json=data,
        headers={"Authorization": token.json()}
    )

    # Проверяем ответ
    assert response.status_code == 201
    json_response = response.json()

    # Проверяем данные в БД
    bot_req = await db_session.execute(select(Bot).where(Bot._administrated_channel_name == json_response["administrated_channel_name"]).options(selectinload(Bot.user), selectinload(Bot.tracked_channels)))
    bot = bot_req.scalars().first()
    
    assert bot.settings == {'setting1': 'value1'}
    assert {ch.channel_unique_name for ch in bot.tracked_channels} == {
        "example1", "t3st_chnnl", "example2"
    }
    assert bot.administrated_channel_name == "example_tracked_channel"
    assert bot.user.username == "s0meone_s0mewhere"


@pytest.mark.asyncio
async def test_bot_craete_not_unique_values(async_test_app):
    jwt_token = await async_test_app.post("/token/", json={"username": "s0meone_s0mewhere", "tg_id": "636531267"})
    print(jwt_token.text)
    data = {
        "is_active": True,
        "administrated_channel_name": "t.me/example_tracked_channel",
        "settings": {
            "setting1": "value1"
        },
        "tracked_channels": [
            {
                "channel_unique_name": "t.me/example1"
            },
            {
                "channel_unique_name": "t.me/example1"
            }
        ]
    }

    response = await async_test_app.post("/bot/create-bot", json=data, headers={"Authorization": jwt_token.json()})
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_bot_create_incorrect_auth_data(async_test_app):
    data = {
        "is_active": True,
        "administrated_channel_name": "t.me/example_tracked_channel",
        "settings": {
            "setting1": "value1"
        },
        "tracked_channels": [
            {
                "channel_unique_name": "t.me/example1"
            }
        ]
    }

    response = await async_test_app.post("/bot/create-bot", json=data, headers={"Authorization": "a"})
    assert response.status_code == 401

        