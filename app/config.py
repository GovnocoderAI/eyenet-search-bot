"""Конфигурация приложения и загрузка переменных окружения."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

load_dotenv(BASE_DIR / ".env")


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Неизменяемый снимок конфигурации."""

    bot_token: str
    admin_id: int
    free_requests: int
    service_name: str

    @property
    def database_path(self) -> Path:
        return DATA_DIR / "bot.db"

    @property
    def log_path(self) -> Path:
        return LOGS_DIR / "bot.log"


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    service_name = os.getenv("SERVICE_NAME", "").strip() or "🛰 EyeNet Search"
    return Settings(
        bot_token=token,
        admin_id=_get_int("ADMIN_ID", 0),
        free_requests=max(1, _get_int("FREE_REQUESTS", 3)),
        service_name=service_name,
    )


def ensure_dirs() -> None:
    """Создаёт служебные каталоги, если их нет."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
