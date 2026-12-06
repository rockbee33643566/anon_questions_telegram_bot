from __future__ import annotations

from aiogram import Bot
from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.utils.deep_linking import create_start_link

import secrets 
import asyncio
import math
from pathlib import Path
from sqlite3 import Row
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .database import Database
from .states import MessageForm
from .keyboards import gen_send_message_keyboard, send_message_keyboad

# === Paths ===
def _get_main_path() -> Path:
    return Path(__file__).parent.parent

def get_database_path(name: str | None = None) -> str:
    if name is None:
        name = "database.db"

    return str(_get_main_path() / name)

def get_dotenv_path() -> str:
    return str(_get_main_path() / ".env")

# === Link === 
def generate_payload() -> str:
    return secrets.token_urlsafe(8)

async def generate_unique_payload(user_repo: UserRepo) -> str:
    payload: str = generate_payload()
    while await user_repo.is_payload(payload):
        payload = generate_payload()

    return payload
        
# === Users === 
class UserRepo:
    def __init__(self, db: Database) -> None:
        self._db: Database = db

    async def add_user(self, user_id: int, payload: str) -> None: 
        if not user_id:
            raise ValueError("user_id is not found.")
        if not payload:
            raise ValueError("payload is not found.")
        
        async with self._db.connection() as conn:
            await conn.execute('''--sql
                INSERT INTO users (user_id, payload, messages_sent, messages_received)
                VALUES (?, ?, 0, 0)
                ''', 
                (user_id, payload)
            )
            await conn.commit()

    async def is_user(self, user_id: int) -> bool:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT 1 FROM users WHERE user_id = ?
                ''',
                (user_id, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return False
        else:
            return True

    async def is_payload(self, payload: str) -> bool:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT 1 FROM users WHERE payload = ?
                ''',
                (payload, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return False
        else:
            return True

    async def increment_messages_sent(self, user_id: int) -> None:
        async with self._db.connection() as conn:
            await conn.execute('''--sql
                UPDATE users 
                    SET messages_sent = messages_sent + 1
                    WHERE user_id = ?
                ''',
                (user_id, )
            )
            await conn.commit()

    async def increment_messages_received(self, user_id: int) -> None:
        async with self._db.connection() as conn:
            await conn.execute('''--sql
                UPDATE users 
                    SET messages_received = messages_received + 1
                    WHERE user_id = ?
                ''',
                (user_id, )
            )
            await conn.commit()

    async def increment_stat(self, sender_user_id: int, recipient_user_id: int) -> None:  
        async with asyncio.TaskGroup() as tg:
            tg.create_task(self.increment_messages_sent(sender_user_id))
            tg.create_task(self.increment_messages_received(recipient_user_id))

    async def get_user_payload(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT payload FROM users WHERE user_id = ?
                ''',
                (user_id, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None: 
            return None
        else:
            return row["payload"]

    async def get_user_id(self, payload: str) -> int | None:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT user_id FROM users WHERE payload = ?
                ''',
                (payload, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None: 
            return None
        else:
            return row["user_id"]

    async def get_messages_sent_stat(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT messages_sent FROM users WHERE user_id = ?
                ''',
                (user_id, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None: 
            return None
        else:
            return row["messages_sent"]

    async def get_messages_received_stat(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute('''--sql
                SELECT messages_received FROM users WHERE user_id = ?
                ''',
                (user_id, )
            )
            row: Row | None = await cursor.fetchone()

        if row is None: 
            return None
        else:
            return row["messages_received"] 

# === User_Utils === 
def get_ids_fo_chank(max_id: int) -> list[list[int]]:
    chank = 10

    return [
        list(range(i*chank, min(i*chank + chank, max_id))) 
            for i in range(math.ceil(max_id / chank))
    ]

# === User_Handlers === 
async def get_or_create_user_link(
        bot: Bot, user_repo: UserRepo, user_id: int
    ) -> str:
    if await user_repo.is_user(user_id): 
        payload = await user_repo.get_user_payload(user_id)
    else:
        payload = await generate_unique_payload(user_repo)
        await user_repo.add_user(user_id, payload)
        
    return await create_start_link(bot, payload) # type: ignore[reportArgumentType]

async def add_user_if_not_exists(user_id: int, user_repo: UserRepo) -> None:
    if await user_repo.is_user(user_id):
        return

    await user_repo.add_user(user_id, await generate_unique_payload(user_repo))  

async def safely_delete_message(bot: Bot, chat_id: int, message_id: int | None) -> None:
    if message_id is None: 
        return

    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramBadRequest: 
        ... 

async def drop_state_and_delete_prompt(bot: Bot, chat_id: int, state: FSMContext) -> None:
    prompt_message_id = await state.get_value("prompt_message_id")
    await state.clear()
    await safely_delete_message(bot, chat_id, prompt_message_id)

async def wait_anon_message(
        message: Message,
        state: FSMContext, 
        target_payload: str
    ) -> None:
    promt: Message = await message.answer(
        ("Здесь можно отправить анонимное сообщение человеку который "
        "опубликовал эту ссылку. Пока что потдерживается только текст."),
        reply_markup=send_message_keyboad)
    
    await state.set_state(MessageForm.waiting_message)
    await state.update_data(target_payload=target_payload, prompt_message_id=promt.message_id)
