from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message
from loguru import logger

from config import Config


class IsAdminMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        if event.from_user.id not in Config.ADMIN_IDS:
            logger.warning(f"Попытка доступа к админ-команде: {event.from_user.id}")
            return

        return await handler(event, data)
