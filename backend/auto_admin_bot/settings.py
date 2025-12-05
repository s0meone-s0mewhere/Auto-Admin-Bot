import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv

if not os.getenv("IS_PROD"):
    env_file = os.getenv("ENV_FILE", "../.env")
    print("Env file", env_file, os.path.abspath("."))
    config = load_dotenv(env_file)

class SettingsMeta(type):
    _instances = {}

    def __new__(cls, name, bases, namespace):
        if name not in cls._instances.keys():
            instance = super().__new__(cls, name, bases, namespace)
            cls._instances[name] = instance
        return cls._instances[name]

class Settings(metaclass=SettingsMeta):
    POSTGRES_USER = os.getenv("POSTGRES_USER")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT")
    POSTGRES_DB_NAME = os.getenv("POSTGRES_DB_NAME")
    _POSTGRES_PASSWORD_FILE = os.getenv("POSTGRES_PASSWORD_FILE")

    JWT_ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    JWT_REFRESH_TOKEN_EXPIRE_DAYS = os.getenv("JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
    BASE_SITE = os.getenv("BASE_SITE")

    IMAGE_DIR = os.getenv("IMAGE_DIR")
    _JWT_SECRET_KEY_FILE = os.getenv("JWT_SECRET_KEY_FILE")
    _TG_TOKEN_FILE = os.getenv("TG_TOKEN_FILE")
    _TG_WEBHOOK_TOKEN_FILE = os.getenv("TG_WEBHOOK_TOKEN_FILE")


    def __call__(self, *args, **kwds):
        print("Settings called")

    @lru_cache
    def _get_info_from_file(self, file_path):
        with open(file_path, "r") as file:
            return file.read().strip()

    @property
    def POSTGRES_PASSWORD(self):
        return self._get_info_from_file(self._POSTGRES_PASSWORD_FILE)
    
    @property
    def JWT_SECRET_KEY(self):
        return self._get_info_from_file(self._JWT_SECRET_KEY_FILE)
    
    @property
    def TG_TOKEN(self):
        return self._get_info_from_file(self._TG_TOKEN_FILE)
    
    @property
    def TG_WEBHOOK_TOKEN(self):
        return self._get_info_from_file(self._TG_WEBHOOK_TOKEN_FILE)

    @property 
    def webhook_url(self):
        return f"{self.BASE_SITE}/api/webhook"

    def strtup(self):
        pass

