from enum import Enum

from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


class DemoCallback(CallbackData, prefix="demo"):
    demo_id: int


class UserKeyboard:
    class Buttons(Enum):
        EXAMPLE = "Пример кнопки"

    @classmethod
    def main(cls) -> InlineKeyboardMarkup:
        keyboard = [
            [
                InlineKeyboardButton(text="Пример inline-кнопки", callback_data=DemoCallback(demo_id=1).pack()),
            ],
        ]

        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    @classmethod
    def example(cls) -> ReplyKeyboardMarkup:
        keyboard = [
            [KeyboardButton(text=cls.Buttons.EXAMPLE.value)],
        ]
        return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)
