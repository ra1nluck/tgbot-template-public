from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboards.user import DemoCallback, UserKeyboard
from states import DemoState


router = Router()


@router.message(Command("start"))
async def start_command(message: Message, state: FSMContext):
    await state.clear()

    await message.answer(
        text="Привет! Это стартовое меню. Выберите действие.",
        reply_markup=UserKeyboard.main(),
    )


@router.callback_query(DemoCallback.filter())
async def demo_callback(callback: CallbackQuery, callback_data: DemoCallback, state: FSMContext):
    await state.set_state(DemoState.first)
    await callback.message.answer(
        text=f"Вы нажали inline-кнопку с ID: {callback_data.demo_id}",
        reply_markup=UserKeyboard.example(),
    )
    await callback.answer()


@router.message(DemoState.first, F.text == UserKeyboard.Buttons.EXAMPLE.value)
async def example_button_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text="Вы нажали кнопку клавиатуры!",
        reply_markup=UserKeyboard.main(),
    )
