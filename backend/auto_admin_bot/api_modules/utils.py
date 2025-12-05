from auto_admin_bot.db.manager import DatabaseManager
from sqlalchemy.ext.asyncio import AsyncSession

async def get_session():
    async with AsyncSession(DatabaseManager().engine) as session:
        yield session
        