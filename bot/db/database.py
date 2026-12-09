from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from sqlite3 import Row

import aiosqlite

from bot.utils.paths import get_database_path, get_sorted_migrations_files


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
        async with self.connection() as conn, conn.cursor() as cursor:
            yield cursor


async def init_db(db: Database) -> None:
    await run_migration(db)


async def run_migration(db: Database) -> None:
    files = get_sorted_migrations_files()

    async with db.cursor() as cursor:
        await cursor.execute("""--sql
            PRAGMA user_version; 
        """)
        row: Row | None = await cursor.fetchone()

    version = row["user_version"] if row is not None else 0

    pending = [(v, f) for v, f in files if v > version]

    async with db.connection() as conn:
        for v, f in pending:
            sql = f.read_text(encoding="utf-8")
            await conn.executescript(sql)
            await conn.commit()
