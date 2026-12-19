# Шаблон Telegram-бота: aiogram 3 + Piccolo + Docker

[Cookiecutter](https://cookiecutter.readthedocs.io/)-шаблон асинхронного Telegram-бота.
Сгенерированный проект запускается только через Docker Compose.

Стек сгенерированного проекта:

- [aiogram 3](https://docs.aiogram.dev/) — фреймворк для ботов;
- [Piccolo ORM](https://piccolo-orm.readthedocs.io/) — асинхронная ORM с миграциями;
- PostgreSQL — основная БД, Redis — хранилище FSM;
- Docker и Docker Compose, Python 3.13;
- [just](https://just.systems/) — короткие команды;
- [uv](https://docs.astral.sh/uv/) — зависимости в образе, ruff на хосте;
- [loguru](https://github.com/Delgan/loguru) — логи, pytest — тесты.

## Что уже есть в боте

- `/start` с inline-кнопкой (`CallbackData`) и пример FSM-сценария с reply-кнопкой.
- `/help` только для админов (`ADMIN_IDS`). Админам команда добавляется в меню бота.
- `UserMiddleware`: на каждое сообщение и callback создаёт или обновляет пользователя в таблице `users`.
- Таблица `User` и первая миграция. Миграции применяются при старте контейнера.
- Логи в файл `/logs/bot.log` (отдельный том) и в stdout контейнера.
- Горячая перезагрузка: `bot/` смонтирован в контейнер, после правок достаточно `just restart`.
- Тесты хендлеров без Telegram (фейковая сессия) на настоящем Postgres.
- `AGENTS.md` с правилами для работы над проектом.

## Требования

- Docker с Docker Compose
- [just](https://just.systems/man/en/packages.html)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- git с настроенными `user.name` и `user.email`: хук после генерации делает первый коммит
  (если не настроены — будет предупреждение, проект всё равно создастся)

## Создание проекта

```bash
uvx cookiecutter gh:<user>/tgbot-template
# или из локальной копии
uvx cookiecutter .
```

Дальше — `README.md` внутри сгенерированного проекта. Коротко:

```bash
cd <project_slug>
cp .env.example .env   # заполнить BOT_TOKEN и ADMIN_IDS
just up
```

### Параметры шаблона

| Параметр | По умолчанию | Где используется |
|---|---|---|
| `project_name` | `Telegram bot` | заголовки README и AGENTS.md |
| `project_slug` | из `project_name`: нижний регистр, `_` вместо пробелов и `-` | имя папки, имена контейнеров, имя БД в `.env.example` |
| `description` | `Telegram bot` | README, `pyproject.toml` |

`project_slug` должен быть корректным именем Python-модуля (`^[a-z][a-z0-9_]*$`).
Это проверяет `hooks/pre_gen_project.py`.

## Структура репозитория

```
.
├── cookiecutter.json              # параметры шаблона
├── hooks/
│   ├── pre_gen_project.py         # проверка project_slug
│   └── post_gen_project.py        # git init -b main + первый коммит
├── .github/workflows/template.yml # CI: генерация, ruff, сборка, миграции, тесты
├── manual/                        # отчёты, планы, заметки (notes/)
├── AGENTS.md                      # правила работы над шаблоном
└── {{ cookiecutter.project_slug }}/
    ├── bot/                       # код бота (Jinja-шаблон)
    ├── docker-compose.yml
    ├── justfile
    ├── .env.example
    ├── AGENTS.md
    └── README.md
```

## Разработка шаблона

Проверяйте изменения на сгенерированном проекте:

```bash
uvx cookiecutter . --no-input -o /tmp/test-bot
cd /tmp/test-bot/telegram_bot
cp .env.example .env
just check
just up
just test
```

То же самое делает CI (`.github/workflows/template.yml`).
Подробные правила — в [AGENTS.md](AGENTS.md), отчёты и планы — в [manual/](manual/).
