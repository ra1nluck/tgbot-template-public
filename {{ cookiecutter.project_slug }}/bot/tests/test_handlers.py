from aiogram.methods import AnswerCallbackQuery, SendMessage
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

from database import User
from keyboards.user import DemoCallback, UserKeyboard
from states import DemoState
from tests.conftest import ADMIN_ID, USER_ID


async def test_start_replies_with_menu(harness):
    await harness.send_message(USER_ID, "/start")

    [reply] = harness.session.sent(SendMessage)
    assert reply.chat_id == USER_ID
    assert isinstance(reply.reply_markup, InlineKeyboardMarkup)


async def test_demo_flow(harness):
    await harness.press_inline(USER_ID, DemoCallback(demo_id=7).pack())

    assert await harness.state(USER_ID) == DemoState.first.state
    [reply] = harness.session.sent(SendMessage)
    assert "7" in reply.text
    assert isinstance(reply.reply_markup, ReplyKeyboardMarkup)
    assert harness.session.sent(AnswerCallbackQuery)

    await harness.send_message(USER_ID, UserKeyboard.Buttons.EXAMPLE.value)

    assert await harness.state(USER_ID) is None
    assert len(harness.session.sent(SendMessage)) == 2


async def test_example_button_ignored_without_state(harness):
    await harness.send_message(USER_ID, UserKeyboard.Buttons.EXAMPLE.value)

    assert harness.session.sent(SendMessage) == []


async def test_help_only_for_admins(harness):
    await harness.send_message(USER_ID, "/help")
    assert harness.session.sent(SendMessage) == []

    await harness.send_message(ADMIN_ID, "/help")
    [reply] = harness.session.sent(SendMessage)
    assert reply.chat_id == ADMIN_ID


async def test_user_created_then_updated(harness):
    await harness.send_message(USER_ID, "/start", username="old_name")
    created = await User.objects().get(User.user_id == USER_ID)
    assert created.username == "old_name"

    await harness.send_message(USER_ID, "/start", username="new_name")
    updated = await User.objects().get(User.user_id == USER_ID)
    assert updated.username == "new_name"
    assert updated.joined_at == created.joined_at
    assert updated.last_action_at > created.last_action_at
