from os import getenv


def _require(name: str) -> str:
    value = getenv(name)
    if not value:
        raise RuntimeError(f"Переменная окружения {name} не задана. Проверьте .env")
    return value


def _admin_ids() -> list[int]:
    raw = _require("ADMIN_IDS")
    try:
        return [int(i) for i in raw.split(",") if i.strip()]
    except ValueError:
        raise RuntimeError(f"ADMIN_IDS должен быть списком чисел через запятую, получено: {raw!r}") from None


class Config:
    BOT_TOKEN = _require("BOT_TOKEN")
    ADMIN_IDS = _admin_ids()

    DATABASE_NAME = _require("DATABASE_NAME")
    DATABASE_USER = _require("DATABASE_USER")
    DATABASE_PASSWORD = _require("DATABASE_PASSWORD")
    DATABASE_HOST = _require("DATABASE_HOST")
    DATABASE_PORT = int(_require("DATABASE_PORT"))

    REDIS_URL = _require("REDIS_URL")

    LOG_FILE = "/logs/bot.log"
