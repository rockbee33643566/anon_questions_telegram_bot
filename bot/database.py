import aiosqlite

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from .utils import get_database_path


class Database:
    def __init__(self, path: str | None = None) -> None:
        if path is None:
            self._path = get_database_path()
        else:
            self._path = path

    @asynccontextmanager
    async def connection(self) -> AsyncGenerator[aiosqlite.Connection]:
        async with aiosqlite.connect(self._path) as conn:
            conn.row_factory = aiosqlite.Row
            yield conn

    @asynccontextmanager
    async def cursor(self) -> AsyncGenerator[aiosqlite.Cursor]:
        async with self.connection() as conn: 
            async with conn.cursor() as cursor:
                yield cursor

async def init_db(db: Database) -> None:
    async with db.connection() as conn:
        await conn.execute('''--sql
            CREATE TABLE IF NOT EXISTS
                users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id BIGINT NOT NULL UNIQUE,
                    payload TEXT NOT NULL,
                    messages_sent INTEGER CHECK (messages_sent >= 0), 
                    messages_received INTEGER CHECK (messages_received >= 0)
                )
        ''')

        await conn.commit()
