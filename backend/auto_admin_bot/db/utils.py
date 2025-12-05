from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from typing import Union, Optional

from .models import User, engine

async def get_user_by_tg_id(tg_id: Union[str, int], session: AsyncSession) -> Optional[User]:
    try:
        return (await session.scalars(select(User).where(User.user_id == int(tg_id)))).one()
    except NoResultFound:
        return None
    except ValueError:
        return None
    
