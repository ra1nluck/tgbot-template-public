import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.storage.base import BaseStorage
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import BotCommand, BotCommandScopeChat
from loguru import logger

from config import Config
from database import Users
from middlewares import UserMiddleware
from piccolo_conf import DB
from routers import setup_routers


USER_COMMANDS = [
    BotCommand(command="start", description="Главное меню"),
]
ADMIN_COMMANDS = [
    *USER_COMMANDS,
    BotCommand(command="help", description="Команды администратора"),
]


async def set_commands(bot: Bot) -> None:
    await bot.set_my_commands(USER_COMMANDS)
    for admin_id in Config.ADMIN_IDS:
        try:
            await bot.set_my_commands(ADMIN_COMMANDS, scope=BotCommandScopeChat(chat_id=admin_id))
        except TelegramBadRequest as e:
            # Telegram не знает чат, пока админ сам не написал боту
            logger.warning(f"Не удалось задать команды админу {admin_id}: {e.message}")


def setup_dispatcher(storage: BaseStorage) -> Dispatcher:
    dp = Dispatcher(storage=storage)

    users = Users()
    dp.message.middleware(UserMiddleware(users))
    dp.callback_query.middleware(UserMiddleware(users))

    setup_routers(dp)
    return dp


async def main() -> None:
    logger.add(Config.LOG_FILE, rotation="10 MB", retention=5)

    bot = Bot(token=Config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = setup_dispatcher(RedisStorage.from_url(Config.REDIS_URL))

    await DB.start_connection_pool()
    try:
        await set_commands(bot)
        me = await bot.get_me()
        logger.info(f"Бот запущен: @{me.username}")
        await dp.start_polling(bot)
    finally:
        await DB.close_connection_pool()
        await dp.storage.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
