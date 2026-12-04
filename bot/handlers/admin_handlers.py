from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

admin_router = Router()

@admin_router.message(Command("admin"))
async def admin_panel(message: Message) -> None:
    pass 