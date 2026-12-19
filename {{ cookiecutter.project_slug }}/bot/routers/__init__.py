from aiogram import Dispatcher

from .admin import router as admin_router
from .user import router as user_router


def setup_routers(dp: Dispatcher):
    dp.include_router(user_router)
    dp.include_router(admin_router)
