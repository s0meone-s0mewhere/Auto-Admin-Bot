from sqlalchemy import Integer, String, Boolean, Column, DateTime, ForeignKey, Table, Enum, Time, Date, select, join, event
from sqlalchemy.orm import relationship, validates, Session, declarative_base, mapped_column, Mapped
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import BigInteger
from sqlalchemy.exc import NoResultFound

from auto_admin_bot.db.manager import DatabaseManager
from auto_admin_bot.copy_detection import get_posts
from auto_admin_bot import ai
from auto_admin_bot.tg_parser import TgParser
from auto_admin_bot.additional_types import TGPost
from auto_admin_bot.additional_exceptions import NoNewsException, NotAnAdminException, TooMuchTasks, TooMuchTrackedChannels
from auto_admin_bot.copy_detection import get_posts

import datetime
import asyncio
import logging
import pytz 
import enum
from collections import OrderedDict
import os

import json
import re

engine = DatabaseManager().engine

Base = declarative_base()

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


bot_channels = Table('bot_channels', Base.metadata, 
    Column("bot_id", Integer(), ForeignKey("bots.id"), primary_key=True), 
    Column("channel_id", Integer(), ForeignKey("channels.id"), primary_key=True), 
)

bot_tasks = Table('bot_tasks', Base.metadata, 
    Column("bot_id", Integer(), ForeignKey("bots.id"), primary_key=True), 
    Column("task_id", Integer(), ForeignKey("tasks.id"), primary_key=True), 
)

class TrackedChannel(Base):
    __tablename__ = "channels"
    id = Column(Integer(), primary_key=True)
    channel_unique_name = Column(String(64), nullable=False, unique=True, name="channel_unique_name")
    _last_posts = Column(JSONB(), name="last_posts")
    last_scan = Column(DateTime(timezone=True), default=datetime.datetime.now(tz=datetime.timezone.utc))
    is_active = Column(Boolean())
    bots = relationship("Bot", secondary=bot_channels, back_populates='tracked_channels', lazy="joined")
    last_posts = []
        
    @property
    def data(self):
        return {
            "id": self.id,
            "channel_unique_name": self.channel_unique_name,
            "last_scan": str(self.last_scan),
            "is_active": self.is_active,
        }
        
    def save_last_posts(self):
        print("Saving last post")
        self._last_posts = json.dumps([i.__dict__ for i in self.last_posts], default=str, ensure_ascii=False)

    def load_last_posts(self):
        if self._last_posts:
            json_posts = json.loads(self._last_posts) 
            self.last_posts = [TGPost(**post) for post in json_posts]


    async def refresh_posts(self):
        print("refresh posts")         
        if not self.last_scan or datetime.datetime.now(tz=datetime.timezone.utc) - self.last_scan > datetime.timedelta(minutes=5):
            try:
                last_post_id = self.last_posts[-1].post_id
            except IndexError:
                posts = await TgParser().get_new_posts(channel_unique_name=self.channel_unique_name)
                self.last_posts = posts
            else:
                # There's a = instead of .update() because setter works only with =. 
                posts = await TgParser().get_new_posts(channel_unique_name=self.channel_unique_name, last_post_id=last_post_id)
                self.last_posts = posts
            finally:
                self.last_scan = datetime.datetime.now(tz=datetime.timezone.utc)

            self.last_posts = [post for post in self.last_posts if datetime.datetime.now(tz=datetime.timezone.utc) - post.date <= datetime.timedelta(days=4)]

        return self.last_posts
    
    def __lt__(self, value):
        if not isinstance(self, TrackedChannel):
            raise ValueError(f"{type(value)} is not a TrackedChannel")
        else:
            return self.channel_unique_name < value.channel_unique_name

@event.listens_for(TrackedChannel, "load")
def load_json(target, context):
    target.load_last_posts()

@event.listens_for(TrackedChannel, "before_update")
@event.listens_for(TrackedChannel, "before_insert")
def dump_json(mapper, connection, target):
    target.save_last_posts()

class Bot(Base):
    __tablename__ = "bots"
    id = Column(Integer(), primary_key=True)
    _is_active = Column(Boolean(), default=False, name="is_active")
    is_admin = Column(Boolean(), default=False)
    settings = Column(JSONB())
    user_id = Column(Integer(), ForeignKey("users.id"))
    user = relationship("User", back_populates="bots")
    administrated_channel_id = Column(BigInteger(), unique=True)
    administrated_channel_name = Column(String(64), nullable=False, unique=True, name="administrated_channel_name")
    tracked_channels = relationship("TrackedChannel", secondary=bot_channels, back_populates='bots', cascade="all, delete")
    tasks = relationship("Task", secondary=bot_tasks, back_populates='bots', lazy="joined")
    _last_written_posts = Column(JSONB(), name="last_written_posts")
    last_written_posts = []

    @property
    def is_active(self):
        return self._is_active
    
    @is_active.setter
    def is_active(self, value):
        print(value)
        if isinstance(value, bool) and value is not None:
            if (not self.is_admin) and value:
                raise NotAnAdminException()
            
            is_tracked_channels_limits_reached = len(self.tracked_channels) > self.user.max_bot_channels
            is_tasks_limits_reached = len(self.tasks) > self.user.daily_posts_max_count

            if value and (is_tasks_limits_reached or is_tracked_channels_limits_reached):
                self._is_active = False
                if is_tracked_channels_limits_reached:
                    raise TooMuchTrackedChannels()
                if is_tasks_limits_reached:
                    raise TooMuchTrackedChannels()
                
                return

            self._is_active = value
            return 
        
        raise ValueError("value must be boolean")

    def save_last_written_posts(self):
        print("Saving selected post")
        self._last_written_posts = json.dumps([i.__dict__ for i in self.last_written_posts], default=str, ensure_ascii=False)

    def load_last_written_posts(self):
        if self._last_written_posts:
            json_posts = json.loads(self._last_written_posts) 
            
            posts = [TGPost(
                text=post["text"], 
                date=datetime.datetime.strptime(post["date"], "%Y-%m-%d %H:%M:%S.%f%z"), 
                images=post["images"], 
                channel=post["channel"], 
                post_id=post["post_id"]
            ) for post in json_posts]
            
            print("posts:", posts)
            datetime.datetime.strftime
            self.last_written_posts = [post for post in posts if datetime.datetime.now(tz=datetime.timezone.utc) - post.date <= datetime.timedelta(days=4)]

    async def refresh_all_channels_posts(self):
        coros = [channel.refresh_posts() for channel in self.tracked_channels]
        result = await asyncio.gather(*coros)
        return result
    
    async def write_post(self):
        if self.administrated_channel_id:
            try:
                posts = get_posts([i for j in await self.refresh_all_channels_posts() for i in j], self.last_written_posts)
            except NoNewsException:
                return
            ollama = ai.Ollama()
            ollama.prompt = "Тебе будут даны тексты  новостей, твоя задача - выбрать самую интересную новость и сделать ее рерайт. Твой ответ должен быть на русском языке и он не должен содержать никаких твоих вводных фраз."
            new_post = await ollama.send_message("\n".join([post.text for post in posts]))
            self.last_written_posts.append(TGPost(text=new_post, date=datetime.datetime.now(tz=datetime.timezone.utc)))
            self.save_last_written_posts()
            return new_post
            
    @classmethod
    async def set_channel_id_by_channel_name(cls, channel_name, channel_id):
        async with AsyncSession(engine) as session:
            query = await session.scalars(select(cls).where(cls.administrated_channel_name == channel_name))

            bot = query.first()
            bot.administrated_channel_id = channel_id
            bot.is_active = True

            await session.commit()

    @classmethod
    async def set_unactive_if_bot_is_not_admin(cls, channel_name):
        async with AsyncSession(engine) as session:
            query = await session.scalars(select(cls).where(cls.administrated_channel_name == channel_name))

            bot = query.first()
            bot.is_active = False
            
            await session.commit()


    @property
    def data(self):
        result = {
            "id": self.id,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "user_id": self.user_id,
            "settings": self.settings,
            "administrated_channel_id": self.administrated_channel_id,
            "administrated_channel_name": self.administrated_channel_name,
            "tracked_channels": [channel.data for channel in self.tracked_channels],
            "tasks": [task.data for task in self.tasks],
        }
        return result

@event.listens_for(Bot, "load")
def load_json(target: Bot, context):
    target.load_last_written_posts()

@event.listens_for(Bot, "before_update")
@event.listens_for(Bot, "before_insert")
def dump_json(mapper, connection, target: Bot):
    target.save_last_written_posts()


class TypeOfSubscriptions(enum.Enum):
    BASIC = {"max_bot_channels": 3, "daily_posts_max_count": 2, "max_bots_count": 1, "level": 3, "price_stars": 450, "daily_price_stars": 15}
    MEDIUM = {"max_bot_channels": 6, "daily_posts_max_count": 4, "max_bots_count": 2, "level": 2, "price_stars": 750, "daily_price_stars": 25}
    PRO = {"max_bot_channels": 9, "daily_posts_max_count": 8, "max_bots_count": 4, "level": 1, "price_stars": 1500, "daily_price_stars": 50}


class User(Base):
    __tablename__ = "users"
    id = Column(Integer(), primary_key=True)
    bots: Mapped[list[Bot]] = relationship("Bot", back_populates='user', lazy="selectin")
    name = Column(String())
    lastname = Column(String())
    user_id = Column(BigInteger(), unique=True)
    username = Column(String())
    subscription_level: TypeOfSubscriptions = Column(Enum(TypeOfSubscriptions), default=None)
    max_bot_channels = Column(Integer(), default=0)
    daily_posts_max_count = Column(Integer(), default=0)
    max_bots_count = Column(Integer(), default=0)
    subscription_exp = Column(DateTime(timezone=True), default=datetime.datetime.now(tz=datetime.timezone.utc))

    def __init__(self, *args, subscription_level=None, **kwargs):
        super().__init__(*args, subscription_level=subscription_level, **kwargs)  

        if subscription_level is not None:
            self.set_restrictions(subscription_level)

    @property
    def data(self):
        result = {
            "id": self.id,
            "name": self.name,
            "last_name": self.lastname,
            "user_id": self.user_id,
            "username": self.username,
            "subscription_level": (self.subscription_level.name if self.subscription_level else None),
            "max_bot_channels": self.max_bot_channels,
            "daily_posts_max_count": self.daily_posts_max_count,
            "max_bots_count": self.max_bots_count,
            "subscription_exp": self.subscription_exp.isoformat()
        }

        return result
    
    def set_restrictions(self, subscription_level):
        if not isinstance(subscription_level, TypeOfSubscriptions):
            raise ValueError("Invalid subscription type")
                
        self.max_bot_channels = subscription_level.value["max_bot_channels"]
        self.daily_posts_max_count = subscription_level.value["daily_posts_max_count"]
        self.max_bots_count = subscription_level.value["max_bots_count"]
    
    def calculate_surcharge(self, new_level: TypeOfSubscriptions):
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        new_price = new_level.value["price_stars"]
        
        # Базовые случаи - полная стоимость
        if self.subscription_level is None or self.subscription_exp <= now:
            return new_price
        
        # Доплата за улучшение подписки
        remaining_days = (self.subscription_exp - now).days
        unused_value = remaining_days * self.subscription_level.value["daily_price_stars"]
        return new_price - unused_value
            

    def calculate_exp_date(self, new_level: TypeOfSubscriptions, surcharge: int):
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        if surcharge == 0 and now > self.subscription_exp:
            return now + datetime.timedelta(days=30)
        elif surcharge < 0:
            overpayment = abs(surcharge) + 1 # доплата в одну звезду за смену подписки
            extra_days = overpayment // new_level.value["daily_price_stars"]
            return now + datetime.timedelta(days=30 + extra_days)
        else:
            return self.subscription_exp + datetime.timedelta(days=30)


    def update_subscription(self, new_level: TypeOfSubscriptions, exp_date: datetime.datetime) -> bool:
        self.subscription_exp = exp_date
        self.subscription_level = new_level
        self.set_restrictions(new_level)

        limits_exceeded = False

        if len(self.bots) > self.max_bots_count:
            limits_exceeded = True
        
        if not limits_exceeded:
            for bot in self.bots:
                if len(bot.tracked_channels) > self.max_bot_channels:
                    limits_exceeded = True
                    break
        
        if limits_exceeded:
            for bot in self.bots: 
                bot._is_active = False
        
        return limits_exceeded
            


@event.listens_for(User, "load")
def check_bots_count(target: User, context):
    if len(target.bots) > target.max_bots_count:

        for bot in target.bots:
            bot._is_active = False

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer(), primary_key=True)
    bots = relationship("Bot", secondary=bot_tasks, back_populates='tasks', lazy="joined")
    execution_time = Column(Time(), unique=True)
    last_execution_date= Column(Date())

    @property
    def data(self):
        return {
            "id": self.id,
            "execution_time": str(self.execution_time),
            "last_execution_date": str(self.last_execution_date)
        }


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)