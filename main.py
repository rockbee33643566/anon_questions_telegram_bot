import asyncio

from aiogram import Bot, Dispatcher

from bot import (
    Database,
    DatabaseMiddleware,
    UserRepo,
    get_config,
    init_db,
    user_router,
)


async def main() -> None:
    config = get_config()
    bt = Bot(token=config.telegram_api)
    dp = Dispatcher()

    database = Database()
    await init_db(database)
    user_repo = UserRepo(db=database)
    db_middleware = DatabaseMiddleware(user_repo)

    user_router.message.middleware(db_middleware)

    dp.include_router(user_router)

    await dp.start_polling(bt)


if __name__ == "__main__":
    asyncio.run(main())
