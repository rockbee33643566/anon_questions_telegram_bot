from __future__ import annotations

import asyncio
from sqlite3 import Row
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bot.db import Database


class UserRepo:
    def __init__(self, db: Database) -> None:
        self._db: Database = db

    async def add_user(self, user_id: int, payload: str, username: str | None) -> None:
        if not user_id:
            raise ValueError("user_id is not found.")
        if not payload:
            raise ValueError("payload is not found.")

        async with self._db.connection() as conn:
            await conn.execute(
                """--sql
                INSERT INTO users (user_id, payload, messages_sent, messages_received, username)
                VALUES (?, ?, 0, 0, ?)
                """,
                (user_id, payload, username),
            )
            await conn.commit()

    async def is_user(self, user_id: int) -> bool:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT 1 FROM users WHERE user_id = ?
                """,
                (user_id,),
            )
            row: Row | None = await cursor.fetchone()

        return row is not None

    async def is_payload(self, payload: str) -> bool:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT 1 FROM users WHERE payload = ?
                """,
                (payload,),
            )
            row: Row | None = await cursor.fetchone()

        return row is not None

    async def increment_messages_sent(self, user_id: int) -> None:
        async with self._db.connection() as conn:
            await conn.execute(
                """--sql
                UPDATE users 
                    SET messages_sent = messages_sent + 1
                    WHERE user_id = ?
                """,
                (user_id,),
            )
            await conn.commit()

    async def increment_messages_received(self, user_id: int) -> None:
        async with self._db.connection() as conn:
            await conn.execute(
                """--sql
                UPDATE users 
                    SET messages_received = messages_received + 1
                    WHERE user_id = ?
                """,
                (user_id,),
            )
            await conn.commit()

    async def increment_stat(self, sender_user_id: int, recipient_user_id: int) -> None:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(self.increment_messages_sent(sender_user_id))
            tg.create_task(self.increment_messages_received(recipient_user_id))

    async def get_user_payload(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT payload FROM users WHERE user_id = ?
                """,
                (user_id,),
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return None
        else:
            return row["payload"]

    async def get_user_id(self, payload: str) -> int | None:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT user_id FROM users WHERE payload = ?
                """,
                (payload,),
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return None
        else:
            return row["user_id"]

    async def get_messages_sent_stat(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT messages_sent FROM users WHERE user_id = ?
                """,
                (user_id,),
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return None
        else:
            return row["messages_sent"]

    async def get_messages_received_stat(self, user_id: int) -> str | None:
        async with self._db.cursor() as cursor:
            await cursor.execute(
                """--sql
                SELECT messages_received FROM users WHERE user_id = ?
                """,
                (user_id,),
            )
            row: Row | None = await cursor.fetchone()

        if row is None:
            return None
        else:
            return row["messages_received"]

    async def get_user_ids(self) -> list[int]:
        async with self._db.cursor() as cursor:
            await cursor.execute("""--sql
                SELECT user_id FROM users
            """)

            rows = await cursor.fetchall()
        return [int(row["user_id"]) for row in rows]

    async def del_user(self, user_id: int) -> None:
        async with self._db.connection() as conn:
            await conn.execute(
                """--sql
                DELETE FROM users WHERE user_id = ?
            """,
                (user_id,),
            )
