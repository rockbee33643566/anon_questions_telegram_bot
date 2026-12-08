from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from .db.repositories import UserRepo


class DatabaseMiddleware(BaseMiddleware):
    def __init__(self, user_repo: UserRepo):
        super().__init__()
        self._ur = user_repo

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["user_repo"] = self._ur
        return await handler(event, data)
