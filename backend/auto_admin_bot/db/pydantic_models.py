from pydantic import BaseModel


class TGLogin(BaseModel):
    username: str
    tg_id: int