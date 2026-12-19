# AGENTS.md — {{ cookiecutter.project_name }}

Telegram-бот на aiogram 3 + Piccolo ORM (PostgreSQL) + Redis (FSM). Запуск только через Docker Compose.

## Правила

- Все команды запускаются через `just` (список — `just --list`). Локального окружения Python нет.
- После каждого законченного изменения — git-коммит (conventional commits: `feat:`, `fix:`, `refactor:`,
  `docs:`, `test:`, `chore:`).
- Не коммитьте `.env`, `data/`, `*.log`.
- Тексты для пользователей и документация — на русском.
- Перед коммитом: `just check` и `just test`. Для правок стиля — `just fix`.

## Устройство

- Код — в `bot/`. Импорты абсолютные от `bot/`: `from config import Config`, `from database import Users`.
- `config.py` читает переменные окружения. Отсутствующая переменная — ошибка при старте.
  `DATABASE_HOST`, `DATABASE_PORT`, `REDIS_URL` задаёт `docker-compose.yml`, а не `.env`.
- `main.py`: `setup_dispatcher()` собирает диспетчер (middleware + роутеры), `main()` запускает polling.
- Роутеры подключаются в `routers/__init__.py`. Роутеры — объекты уровня модуля, подключаются один раз.
- Хендлеры не обращаются к таблицам напрямую: запросы — в классах из `database/services/`.
- `UserMiddleware` на каждое сообщение и callback создаёт или обновляет пользователя и кладёт его в `data["user"]`.
- Админ-хендлеры — в `routers/admin.py`. Доступ проверяет `IsAdminMiddleware` по `ADMIN_IDS`.
- Клавиатуры — в `keyboards/`, состояния FSM — в `states.py`.
- Время хранится в `Timestamp` без часового пояса. Используйте `datetime.now()` (в контейнере `TZ=Europe/Moscow`).
- Логи: loguru, файл `/logs/bot.log` в томе `logs` (ротация 10 MB, 5 файлов).

## Docker

- `./bot` смонтирован в `/app`: изменения кода применяются через `just restart`.
- Окружение Python — `/opt/venv` в образе. После изменения зависимостей нужен `just up` (пересборка).
- Добавить зависимость: `cd bot && uv add --no-sync <пакет>`, затем `just up`. `uv.lock` коммитится.
- Контейнер работает от пользователя с UID/GID из `APP_UID`/`APP_GID` (по умолчанию 1000),
  чтобы файлы в `bot/` (например, новые миграции) принадлежали пользователю хоста.

## Миграции

- Изменили `database/tables.py` → `just migrate-new "описание"` → проверить файл в
  `database/piccolo_migrations/` → `just migrate-up`.
- Миграции применяются автоматически при старте контейнера.
- Не редактируйте уже применённые миграции, создавайте новые.

## Тесты

- `just test` запускает pytest в контейнере бота (с настоящим Postgres из compose).
- Telegram не нужен: `tests/conftest.py` подаёт апдейты в диспетчер через `dp.feed_update`
  с фейковой сессией (`FakeSession`) и `MemoryStorage`.
- `BotHarness`: `send_message()`, `press_inline()`, `state()`. Отправленные ботом запросы —
  `harness.session.sent(SendMessage)`.
- Тесты используют пользователей `USER_ID` / `ADMIN_ID` и удаляют их записи после себя.
- Новый хендлер — новый тест в `tests/`.
