from pydantic import BaseModel, field_validator
from typing import Literal
from fastapi import UploadFile
from typing import Annotated, Optional
import datetime
import re

def get_channel_unique_name(value):
    try: 
        channel_unique_name = re.search(r"^(?:(?:https?://)?t\.me/|@)?([A-z0-9_+]+)$", value).group(1)
    except AttributeError:
        print("wrong url")
        return
    
    # for private channels
    if channel_unique_name.startswith("+"):
        return 
    
    return channel_unique_name

class TokenData(BaseModel):
    tg_id: str
    password: str
    exp_time: datetime.datetime

class TGLogin(BaseModel):
    username: str
    tg_id: int

class TrackedChannelData(BaseModel):
    channel_unique_name: str

    @field_validator("channel_unique_name", mode="before")
    @classmethod
    def parse_channel_unique_name(cls, url):
        name = get_channel_unique_name(url)
        print(name)
        return name if name is not None else ""

class TgInitData(BaseModel):
    init_data: str

class Tasks(BaseModel):
    execution_time: datetime.time
    
    @field_validator("execution_time", mode="before")
    @classmethod
    def check_timestamps(cls, execution_time):
        return datetime.datetime.strptime(execution_time,"%H:%M%z").astimezone(datetime.timezone.utc).time()
    
        
class BotData(BaseModel):
    is_active: bool
    settings: dict = None
    administrated_channel_name: str
    tracked_channels: list[TrackedChannelData]
    tasks: Optional[list[Tasks]] = None

    @field_validator("administrated_channel_name", mode="before")
    @classmethod
    def check_administrated_channel_name(cls, administrated_channel_name):
        return get_channel_unique_name(administrated_channel_name)

    @field_validator("tracked_channels", mode="after")
    @classmethod
    def check_tracked_channels(cls, tracked_channels):
        return [channel for channel in tracked_channels if channel.channel_unique_name]

