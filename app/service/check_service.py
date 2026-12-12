import asyncio
import inspect
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.config import ACCEPTED, BAN_LAST_USER, DB_REQUEST_LIMIT_ON_CHECKING, DEFAULT_LIMIT, IUL, PANEL_TYPE, STL
from app.db.models import ExceptedIP, UserLimit
from app.models.user import User
from app.nobetnode import nodes
from app.db import excepted_ips
from app.notification.telegram import send_notification_with_reply_markup
from app.storage.base import BaseStorage
from app.db.db_base import DBBase

logger = logging.getLogger(__name__)


class CheckService:

    def __init__(self, storage: BaseStorage, specify_limit_db: DBBase):
        self._storage = storage
        self._specify_limit_db = specify_limit_db
        self._in_process_ips = []
        self.repeated_out_of_limits = []
        self.sem = asyncio.Semaphore(DB_REQUEST_LIMIT_ON_CHECKING)

    async def check(self, user: User):

        async with self.sem:
            specify_user = self._specify_limit_db.get(
                UserLimit.name == user.name)

            if inspect.isawaitable(specify_user):
                specify_user = await specify_user

        user_limit = specify_user.limit if specify_user is not None else DEFAULT_LIMIT

        if user_limit == 0 or excepted_ips.get(ExceptedIP.ip == user.ip):
            return

        await asyncio.to_thread(self._storage.add_user,user)

        users = await asyncio.to_thread(self._storage.get_users,user.name)

        if len(users) > user_limit and user.ip not in self._in_process_ips:
            userByEmail = await asyncio.to_thread(self._storage.get_user,user.name)
            userLast = await asyncio.to_thread(self._storage.get_last_user,user.name)

            if userByEmail is None:
                return

            self.repeated_out_of_limits.append(user)

            rl_len = userByEmail and len(list(filter(lambda x: x.name == userByEmail.name and x.ip ==
                                     userByEmail.ip, self.repeated_out_of_limits))) or 0
            rl_last_len = userLast and len(list(filter(
                lambda x: x.name == userLast.name and x.ip == userLast.ip, self.repeated_out_of_limits))) or 0

            logger.debug(f"rl length: {rl_len}")
            logger.debug(f"rl last length: {rl_last_len}")

            if rl_len < STL or rl_last_len < STL:
                if abs(rl_len-rl_last_len) > IUL:
                    self.repeated_out_of_limits = [
                        r for r in self.repeated_out_of_limits if r.name != userByEmail.name and r.ip != userByEmail.ip]
                    self.repeated_out_of_limits = [
                        r for r in self.repeated_out_of_limits if r.name != user.name and r.ip != user.ip]
                    self._storage.delete_user(userByEmail.name, userByEmail.ip)
                return
            self.repeated_out_of_limits = [
                r for r in self.repeated_out_of_limits if r.name != userByEmail.name and r.ip != userByEmail.ip]
            self.repeated_out_of_limits = [
                r for r in self.repeated_out_of_limits if r.name != user.name and r.ip != user.ip]

            self._in_process_ips.append(userByEmail.ip)

            await self.ban_user(userLast if BAN_LAST_USER else userByEmail)

            self._in_process_ips.remove(userByEmail.ip)

            self._storage.delete_user(userByEmail.name, userByEmail.ip)

            if PANEL_TYPE == "pasarguard" and specify_user and specify_user.real_name:
                name = specify_user.real_name
            else:
                name = userByEmail.name

            log_message = 'banned user ' + name + " with ip " + userByEmail.ip + \
                '\nnode: '+userByEmail.node + "\ninbound: "+userByEmail.inbound
            if ACCEPTED:
                log_message += '\naccepted: '+userByEmail.accepted
            logger.info(log_message)
            await send_notification_with_reply_markup(log_message, InlineKeyboardMarkup([[InlineKeyboardButton("Unban IP", callback_data=userByEmail.ip)]]))

    async def ban_user(self, user: User):
        for node in nodes.keys():
            try:
                await nodes[node].BanUser(user)
            except Exception as err:
                logger.error('error: ', err)
