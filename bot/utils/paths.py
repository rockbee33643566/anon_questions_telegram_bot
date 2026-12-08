from pathlib import Path


def _get_main_path() -> Path:
    return Path(__file__).parent.parent.parent


def get_database_path(name: str | None = None) -> str:
    if name is None:
        name = "database.db"

    return str(_get_main_path() / name)


def get_dotenv_path() -> str:
    return str(_get_main_path() / ".env")
