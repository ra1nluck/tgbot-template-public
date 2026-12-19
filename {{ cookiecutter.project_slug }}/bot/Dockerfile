# syntax=docker/dockerfile:1.9
FROM astral/uv:python3.13-trixie-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project

# --- Runtime ---
FROM astral/uv:python3.13-trixie-slim AS runtime

# UID/GID совпадают с пользователем хоста, чтобы файлы в bind mount ./bot были доступны обоим
ARG UID=1000
ARG GID=1000

RUN groupadd --gid ${GID} appuser \
    && useradd --uid ${UID} --gid ${GID} --create-home appuser \
    && mkdir /logs \
    && chown appuser:appuser /logs

# Окружение вне /app: bind mount ./bot:/app его не перекрывает
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Moscow

COPY --from=builder --chown=appuser:appuser /opt/venv /opt/venv

WORKDIR /app
COPY --chown=appuser:appuser . /app

USER appuser

CMD ["sh", "-c", "piccolo migrations forwards database && python main.py"]
