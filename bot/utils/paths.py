from pathlib import Path


def _get_main_path() -> Path:
    return Path(__file__).parent.parent.parent


def _get_main_bot_path() -> Path:
    return Path(__file__).parent.parent


def get_database_path(name: str | None = None) -> str:
    if name is None:
        name = "tmp_database.db"

    return str(_get_main_path() / name)


def get_dotenv_path() -> str:
    return str(_get_main_path() / ".env")


def get_migrations_path() -> Path:
    return _get_main_bot_path() / "db" / "migrations"


def get_sorted_migrations_files() -> list[tuple[int, Path]]:
    files = get_migrations_path().glob("*.sql")

    return sorted(
        ((int(f.name.split("_", 1)[0]), f) for f in files), key=lambda x: x[0]
    )
