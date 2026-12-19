# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Стек

- [aiogram 3](https://docs.aiogram.dev/) — фреймворк для Telegram-ботов
- [Piccolo ORM](https://piccolo-orm.readthedocs.io/) — асинхронная ORM с миграциями
- PostgreSQL — база данных, Redis — хранилище состояний FSM
- Docker и Docker Compose — запуск всего проекта
- [just](https://just.systems/) — короткие команды
- [uv](https://docs.astral.sh/uv/) — зависимости (внутри образа) и запуск ruff на хосте

## Требования

- Docker с Docker Compose
- just
- uv — для `just check` / `just fix` и `uv add`

## Запуск

1. Создайте `.env` и заполните его:

   ```bash
   cp .env.example .env
   ```

   - `BOT_TOKEN` — токен от [@BotFather](https://t.me/BotFather);
   - `ADMIN_IDS` — Telegram ID админов через запятую;
   - `DATABASE_*` — имя, пользователь и пароль БД;
   - на Linux, если `id -u` / `id -g` не равны 1000, задайте `APP_UID` / `APP_GID`.

2. Запустите:

   ```bash
   just up
   ```

   Контейнер бота при старте применяет миграции, затем запускает бота.

3. Логи:

   ```bash
   just logs        # вывод контейнера
   just logs-file   # файл /logs/bot.log из тома logs
   ```

## Разработка

Папка `bot/` смонтирована в контейнер. После изменения кода достаточно перезапуска:

```bash
just restart
```

Пересборка (`just up`) нужна только после изменения зависимостей (`pyproject.toml`, `uv.lock`)
или `Dockerfile`.

Добавить зависимость:

```bash
cd bot
uv add --no-sync <пакет>      # обновит pyproject.toml и uv.lock
cd ..
just up
```

### Миграции

Команды выполняются внутри контейнера, адрес БД настраивать не нужно.

```bash
just migrate-new "описание"   # после изменения bot/database/tables.py
just migrate-up               # применить
just migrate-down             # откатить последнюю
just migrate-check            # статус
```

### Подключение к БД с хоста

Postgres доступен на `localhost:5441` (порт меняется через `DATABASE_EXTERNAL_PORT` в `.env`).
Логин и пароль — из `.env`.

### Качество кода

```bash
just test      # тесты в контейнере (Postgres поднимается автоматически)
just check     # ruff без изменений файлов
just fix       # исправить и отформатировать
```

## Все команды

```bash
just --list
```

## Структура

```
.
├── bot/
│   ├── main.py                # точка входа, сборка диспетчера
│   ├── config.py              # настройки из переменных окружения
│   ├── piccolo_conf.py        # подключение к PostgreSQL
│   ├── database/
│   │   ├── tables.py          # таблицы
│   │   ├── services/          # запросы к БД
│   │   ├── piccolo_app.py
│   │   └── piccolo_migrations/
│   ├── middlewares/           # пользователь в БД, проверка админа
│   ├── routers/               # хендлеры
│   ├── keyboards/
│   ├── states.py              # состояния FSM
│   ├── tests/
│   ├── pyproject.toml
│   ├── uv.lock
│   └── Dockerfile
├── docker-compose.yml
├── justfile
├── .env.example
└── AGENTS.md                  # правила для работы над проектом (в том числе для ИИ-агентов)
```
