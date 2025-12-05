import datetime
import jwt
import enum
from fastapi import Depends, HTTPException, status, APIRouter, Header, Form
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from aiogram.utils.web_app import WebAppInitData, WebAppUser
from typing import Union, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from .utils import get_session
from typing import Annotated
from datetime import timedelta, timezone
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from auto_admin_bot.db import *
from auto_admin_bot.settings import Settings
from .pydantic_models import *

from aiogram.utils.web_app import safe_parse_webapp_init_data, check_webapp_signature

# --- ВАШИ КЛАССЫ TOKEN И TokenTypes ---

class TokenTypes(enum.Enum):
    refresh = "refresh"
    access = "access"


class Token:
    def __init__(self, sub, type: TokenTypes, exp: Optional[datetime.datetime] = None):
        self.sub = sub
        self.exp = exp
        self.type = type

    def encode(self) -> str:
        exp_map = {
            TokenTypes.refresh: datetime.datetime.now(timezone.utc) + timedelta(days=int(Settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)),
            TokenTypes.access: datetime.datetime.now(timezone.utc) + timedelta(minutes=int(Settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES))
        }
        if not self.exp:
            self.exp = exp_map[self.type]

        to_encode = {"sub": str(self.sub), "exp": self.exp, "type": self.type.value}
        return jwt.encode(to_encode, Settings().JWT_SECRET_KEY, algorithm=Settings.JWT_ALGORITHM)
    
    @classmethod
    def decode(cls, token: str):
        if not token:
            raise AttributeError("empty token")
        payload = jwt.decode(jwt=str(token), key=Settings().JWT_SECRET_KEY, algorithms=Settings.JWT_ALGORITHM)
        return cls(sub=payload["sub"], type=TokenTypes(payload["type"]), exp=datetime.datetime.fromtimestamp(payload["exp"], tz=timezone.utc))

async def get_session():
    async with AsyncSession(DatabaseManager().engine) as session:
        yield session
        
async def get_init_data(init_data: Annotated[str, Form()]) -> WebAppInitData:
    try:
        return safe_parse_webapp_init_data(token=Settings().TG_TOKEN, init_data=init_data)
    except ValueError:
        raise CredentialsException("wrong init data")

class CredentialsException(HTTPException):
    def __init__(self, detail = "Could not validate credentials", headers = {"WWW-Authenticate": "Bearer"}):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers=headers)

router = APIRouter(
    prefix="/auth"
)
security = HTTPBearer()

async def get_current_user(authorization: Annotated[str, Header()], session: AsyncSession = Depends(get_session)) -> User:
    token = str(authorization).removeprefix("Bearer ")

    if not token:
        raise CredentialsException("Token missing")

    try:
        payload = Token.decode(token)     
    except ExpiredSignatureError:
        raise CredentialsException("Expired token")         
    except InvalidTokenError:
        raise CredentialsException("Invalid token")
    except AttributeError:
        raise CredentialsException("Invalid token format")
    
    tg_id = payload.sub
    if tg_id is None:
        raise CredentialsException("Wrong tg_id in token payload")
    
    user = await get_user_by_tg_id(int(tg_id), session)
    if user:
        return user
    else: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found in DB")


@router.post("/token")
async def login(init_data: Annotated[str, Depends(get_init_data)], session: Annotated[AsyncSession, Depends(get_session)]):  
    id = init_data.user.id
    
    user = await get_user_by_tg_id(id, session)
    
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="no user found")
        
    access_token = Token(sub=id, type=TokenTypes.access)
    response = JSONResponse({"access_token": access_token.encode()})
    return response