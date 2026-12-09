from aiogram.filters import BaseFilter
from aiogram.types import Message


class AdminFilter(BaseFilter):
    def __init__(self, admin_ids: list[int]) -> None:
        super().__init__()
        self._admin_ids: list[int] = admin_ids

    async def __call__(self, message: Message) -> bool:
        if message.from_user is None:
            return False
        return message.from_user.id in self._admin_ids
