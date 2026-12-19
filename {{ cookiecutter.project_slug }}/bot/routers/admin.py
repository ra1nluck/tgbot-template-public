from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from middlewares import IsAdminMiddleware


router = Router()
router.message.middleware(IsAdminMiddleware())


@router.message(Command("help"))
async def show_help(message: Message):
    await message.answer("Команды администратора:\n\n/help — эта справка")
