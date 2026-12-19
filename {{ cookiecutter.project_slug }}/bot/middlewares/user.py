from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message
from loguru import logger

from database import Users


class UserMiddleware(BaseMiddleware):
    def __init__(self, users: Users):
        self.users = users

    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any],
    ) -> Any:
        tg_user = event.from_user

        user, created = await self.users.register_activity(
            user_id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name,
        )
        if created:
            logger.info(f"Новый пользователь: {tg_user.id} - @{tg_user.username}")

        data["user"] = user
        return await handler(event, data)
