from datetime import datetime
from itertools import count

import pytest

from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.methods import GetMe, SendMessage, TelegramMethod
from aiogram.types import Chat, Message, Update
from aiogram.types import User as TgUser

from config import Config
from database import User
from main import setup_dispatcher
from piccolo_conf import DB


USER_ID = 900_000_001
ADMIN_ID = 900_000_002


class FakeSession(BaseSession):
    """Сессия без сети: запоминает вызовы Bot API и возвращает правдоподобные ответы."""

    def __init__(self):
        super().__init__()
        self.requests: list[TelegramMethod] = []

    async def make_request(self, bot, method, timeout=None):
        self.requests.append(method)
        if isinstance(method, GetMe):
            return TgUser(id=1, is_bot=True, first_name="Test", username="test_bot")
        if isinstance(method, SendMessage):
            return Message(
                message_id=len(self.requests),
                date=datetime.now(),
                chat=Chat(id=method.chat_id, type="private"),
                text=method.text,
            )
        return True

    async def close(self):
        pass

    async def stream_content(self, *args, **kwargs):
        yield b""

    def sent(self, method_type: type[TelegramMethod]) -> list:
        return [r for r in self.requests if isinstance(r, method_type)]


class BotHarness:
    def __init__(self, dp: Dispatcher):
        self.session = FakeSession()
        self.bot = Bot("42:TEST", session=self.session)
        self.dp = dp
        self._update_ids = count(1)

    @staticmethod
    def _from(user_id: int, username: str) -> dict:
        return {"id": user_id, "is_bot": False, "first_name": "Test", "username": username}

    async def send_message(self, user_id: int, text: str, username: str = "tester") -> None:
        message = {
            "message_id": 1,
            "date": 0,
            "chat": {"id": user_id, "type": "private"},
            "from": self._from(user_id, username),
            "text": text,
        }
        if text.startswith("/"):
            message["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
        await self._feed({"message": message})

    async def press_inline(self, user_id: int, data: str, username: str = "tester") -> None:
        await self._feed(
            {
                "callback_query": {
                    "id": "1",
                    "chat_instance": "1",
                    "from": self._from(user_id, username),
                    "data": data,
                    "message": {"message_id": 1, "date": 0, "chat": {"id": user_id, "type": "private"}, "text": "-"},
                }
            }
        )

    async def state(self, user_id: int) -> str | None:
        return await self.dp.fsm.get_context(self.bot, chat_id=user_id, user_id=user_id).get_state()

    async def _feed(self, payload: dict) -> None:
        update = Update.model_validate({"update_id": next(self._update_ids), **payload})
        await self.dp.feed_update(self.bot, update)


@pytest.fixture(scope="session", autouse=True)
async def db_pool():
    await DB.start_connection_pool()
    yield
    await DB.close_connection_pool()


@pytest.fixture(autouse=True)
async def clean_users(monkeypatch):
    monkeypatch.setattr(Config, "ADMIN_IDS", [ADMIN_ID])
    await User.delete().where(User.user_id.is_in([USER_ID, ADMIN_ID]))
    yield
    await User.delete().where(User.user_id.is_in([USER_ID, ADMIN_ID]))


@pytest.fixture(scope="session")
def dispatcher() -> Dispatcher:
    # роутеры — объекты уровня модуля и подключаются к диспетчеру только один раз
    return setup_dispatcher(MemoryStorage())


@pytest.fixture
async def harness(dispatcher) -> BotHarness:
    harness = BotHarness(dispatcher)
    for user_id in (USER_ID, ADMIN_ID):
        await dispatcher.fsm.get_context(harness.bot, chat_id=user_id, user_id=user_id).clear()
    return harness
