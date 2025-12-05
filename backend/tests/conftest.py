import pytest
import asyncio
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from auto_admin_bot import db
from auto_admin_bot.main import app
import os
from dotenv import load_dotenv
import sys




@pytest.fixture(scope="module")
def test_app():
    client = TestClient(app)
    yield client  # testing happens here


@pytest_asyncio.fixture(scope="module")
async def async_test_app():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://127.0.0.1") as client:
        yield client


@pytest.fixture(scope="session")
def event_loop(request):
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def db_session(async_engine):
    """Создаем изолированную сессию для каждого теста"""
    async_session = async_sessionmaker(
        async_engine, 
        expire_on_commit=False, 
        class_=AsyncSession
    )
    
    async with async_session() as session:
        # Начинаем транзакцию
        await session.begin()
        
        try:
            yield session
        finally:
            # Откатываем транзакцию после теста
            await session.rollback()

@pytest_asyncio.fixture(scope="function")
async def db_session():
    engine = db.DatabaseManager().engine
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False, autocommit=False)

    async with sessionmaker() as s:
        async with engine.begin() as conn:
            await conn.run_sync(db.Base.metadata.create_all)

        yield s

    async with engine.begin() as conn:
        await conn.run_sync(db.Base.metadata.drop_all)

    await engine.dispose()

# @pytest_asyncio.fixture(scope="function")
# async def db_session(session_manager):
#     async with session_manager["sessionmaker"]() as session:
#         transaction = await session.begin()
#         yield session
#         await transaction.rollback()

@pytest_asyncio.fixture(autouse=True)
async def test_data(db_session):
    for table in reversed(db.Base.metadata.sorted_tables):
        await db_session.execute(table.delete())

    user1 = db.User(name='Hello from test module', lastname='Doe', subscription_level=db.TypeOfSubscriptions.BASIC)
    user2 = db.User(name="Artem", lastname="Emelyanov", user_id=636531267, username="s0meone_s0mewhere", subscription_level=db.TypeOfSubscriptions.PRO)
    
    db_session.add(user1)
    db_session.add(user2)
    
    bot1 = db.Bot(is_active=True, settings={'setting1': 'value1'}, user=user2, administrated_channel_name="https://t.me/t3st_chnnl")
    bot2 = db.Bot(is_active=False, settings={'setting2': 'value2'}, user=user2, administrated_channel_name="t.me/test_channel_for_bot14")

    db_session.add(bot1)
    db_session.add(bot2)
    
    channel1 = db.TrackedChannel(channel_unique_name="https://t.me/t3st_chnnl", last_posts=[], last_scan=None, is_active=True)
    channel2 = db.TrackedChannel(channel_unique_name="t.me/test_channel_for_bot14", last_posts=[], last_scan=None, is_active=True)
    
    db_session.add(channel1)
    db_session.add(channel2)
    # Установка связей между Bot и TrackedChannel
    bot1.tracked_channels.append(channel1)
    bot1.tracked_channels.append(channel2)
    bot2.tracked_channels.append(channel1)

    await db_session.commit()
    yield


# @pytest.fixture(autouse=True, scope="function")
# def set_env():
#     print("set envfile")
#     os.environ["ENV_FILE"] = "../../.env.test"