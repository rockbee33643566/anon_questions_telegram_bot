from collections.abc import Awaitable, Callable, Iterable
from typing import Any

from aiogram import BaseMiddleware, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, TelegramObject

from bot.utils.telegram.messages import drop_state_and_delete_prompt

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


class DropAwaitMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.text:
            bot: Any | None = data.get("bot")
            state: Any | None = data.get("state")
            message: Message = event

            if isinstance(bot, Bot) or isinstance(state, FSMContext):
                await drop_state_and_delete_prompt(bot, message.chat.id, state)  # type: ignore

        return await handler(event, data)


class AdminIdsMiddleware(BaseMiddleware):
    def __init__(self, admin_ids: Iterable[int]) -> None:
        super().__init__()
        self._admin_ids = admin_ids

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.from_user is not None:
            data["admin_ids"] = self._admin_ids

        return await handler(event, data)
