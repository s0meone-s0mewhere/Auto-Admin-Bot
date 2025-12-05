import sys
import psycopg
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import create_engine
from auto_admin_bot.settings import Settings
from sqlalchemy.exc import OperationalError

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

class ManagerMeta(type):
    _instances = {}

    def __new__(cls, name, bases, namespace):
        if name not in cls._instances.keys():
            instance = super().__new__(cls, name, bases, namespace)
            cls._instances[name] = instance
        return cls._instances[name]

class DatabaseManager(metaclass=ManagerMeta):
    user = Settings().POSTGRES_USER
    password = Settings().POSTGRES_PASSWORD
    host = Settings().POSTGRES_HOST
    port = Settings().POSTGRES_PORT
    db_name = Settings().POSTGRES_DB_NAME


    @property
    def full_path(self):
        return f"postgresql+psycopg://{self.user}:{self.password}@{self.host}:{self.port}/{self.db_name}"
    
    async def create_database(self):
        conn = await psycopg.connect(user=self.user, password=self.password, host=self.host, port=self.port)
        try:
            await conn.execute(f'CREATE DATABASE {self.db_name}')
            print(f'База данных "{self.db_name}" успешно создана.')
        except psycopg.DatabaseError:
            print(f'База данных "{self.db_name}" уже существует.')

    @property
    def engine(self, *args, **kwargs):
        try:
            getattr(self, "_engine")
        except AttributeError:
            self._engine = create_async_engine(self.full_path, pool_size=10, pool_pre_ping=True, max_overflow=0, future=True, *args, **kwargs)
        
        return self._engine
    