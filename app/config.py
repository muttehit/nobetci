"""loads config files from environment and env file"""

from enum import Enum

from decouple import config
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_DATABASE_URL = config(
    "SQLALCHEMY_DATABASE_URL", default="sqlite:///nobetci.sqlite3"
)
SQLALCHEMY_CONNECTION_POOL_SIZE = config(
    "SQLALCHEMY_CONNECTION_POOL_SIZE", default=10, cast=int
)
SQLALCHEMY_CONNECTION_MAX_OVERFLOW = config(
    "SQLALCHEMY_CONNECTION_MAX_OVERFLOW", default=-1, cast=int
)
DB_REQUEST_LIMIT_ON_CHECKING = config(
    "DB_REQUEST_LIMIT_ON_CHECKING", default=10, cast=int
)
CACHE_TTL = config("CACHE_TTL", default=300, cast=int)

DEFAULT_LIMIT = config("DEFAULT_LIMIT", cast=int, default=0)
STATUS_STORAGE = config("STATUS_STORAGE", default="local")
ACCEPTED = config("ACCEPTED", cast=bool, default=False)

PANEL_USERNAME = config("PANEL_USERNAME", default="")
PANEL_PASSWORD = config("PANEL_PASSWORD", default="")
PANEL_APIKEY = config("PANEL_APIKEY", default=None)
PANEL_ADDRESS = config("PANEL_ADDRESS", default="")
PANEL_CUSTOM_NODES_ENV = config("PANEL_CUSTOM_NODES", default=None)
PANEL_CUSTOM_NODES = PANEL_CUSTOM_NODES_ENV and [
    x.strip() for x in PANEL_CUSTOM_NODES_ENV.split(",") if x.strip()] or None
PANEL_NODE_RESET = config("PANEL_NODE_RESET", cast=int, default=8192)
PANEL_TYPE = config("PANEL_TYPE", default="marzneshin")
SYNC_WITH_PANEL = config("SYNC_WITH_PANEL", cast=bool, default=False)

BAN_INTERVAL = config("BAN_INTERVAL", cast=int, default=300)
STL = config("STL", cast=int, default=10)
IUL = config("IUL", cast=int, default=50)
BAN_LAST_USER = config("BAN_LAST_USER", cast=bool, default=False)
USER_TTL = config("USER_TTL", cast=int, default=120)

REDIS = config("REDIS", cast=bool, default=False)
REDIS_HOST = config("REDIS_HOST", default="localhost")
REDIS_PORT = config("REDIS_PORT", cast=int, default=6379)
REDIS_USERNAME = config("REDIS_USERNAME", default=None)
REDIS_PASSWORD = config("REDIS_PASSWORD", default=None)

API_USERNAME = config("API_USERNAME", default=None)
API_PASSWORD = config("API_PASSWORD", default=None)

SECRET_KEY = config("SECRET_KEY", default="")
ALGORITHM = config("ALGORITHM", default="HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = config(
    "ACCESS_TOKEN_EXPIRE_MINUTES", cast=int, default=1440)

TELEGRAM_API_TOKEN = config("TELEGRAM_API_TOKEN", default=None)
TELEGRAM_ADMIN_ID = config("TELEGRAM_ADMIN_ID", default="",
                           cast=lambda v: [
                               int(i) for i in filter(str.isdigit, (s.strip() for s in v.split(",")))
                           ],)
TELEGRAM_LOGGER_CHANNEL_ID = config(
    "TELEGRAM_LOGGER_CHANNEL_ID", cast=int, default=0)
TELEGRAM_LOGS = config("TELEGRAM_LOGS", cast=bool, default=True)


UVICORN_HOST = config("UVICORN_HOST", default="0.0.0.0")
UVICORN_PORT = config("UVICORN_PORT", cast=int, default=8307)
UVICORN_UDS = config("UVICORN_UDS", default=None)
UVICORN_SSL_CERTFILE = config("UVICORN_SSL_CERTFILE", default=None)
UVICORN_SSL_KEYFILE = config("UVICORN_SSL_KEYFILE", default=None)

DEBUG = config("DEBUG", cast=bool, default=False)
DOCS = config("DOCS", cast=bool, default=False)
