import logging
from app.config import CACHE_TTL
from app.db.db_base import DBBase
from app.models.panel import Panel
from app.models.user import UserLimit
from app.utils.panel.pasarguard_panel import get_user
from cachetools import TTLCache

logger = logging.getLogger(__name__)


class PasarGuardDB(DBBase):
    def __init__(self, panel: Panel):
        self.panel = panel
        self.cache = TTLCache(maxsize=100000, ttl=CACHE_TTL)

    def save(self) -> None:
        ""

    def add(self, data):
        ''

    def delete(self, condition: callable):
        ''

    def update(self, condition: callable, data):
        ''

    async def get(self, condition: callable):
        username = getattr(condition.right, "value", condition.right)

        if username in self.cache:
            return UserLimit(name=self.cache[username].name, limit=self.cache[username].limit, real_name=self.cache[username].real_name)

        self.cache[username] = UserLimit(name=username, limit=0)
        user = await get_user(self.panel, username)
        userlimit=UserLimit(
            name=username, limit=int(user["hwid_limit"] or 0), real_name= user["username"])
        self.cache[username] = userlimit
        logger.debug(userlimit)
        return userlimit

    def get_all(self, condition: callable):
        ''
