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


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw.strip())
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Неизменяемый снимок конфигурации."""

    bot_token: str
    admin_id: int
    free_requests: int
    service_name: str
    history_limit: int
    max_file_kb: int
    payment_success_chance: float
    payment_fail_chance: float
    starting_credits: int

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
        history_limit=max(1, _get_int("HISTORY_LIMIT", 20)),
        max_file_kb=max(1, _get_int("MAX_FILE_KB", 1024)),
        payment_success_chance=min(1.0, max(0.0, _get_float("PAYMENT_SUCCESS_CHANCE", 0.10))),
        payment_fail_chance=min(1.0, max(0.0, _get_float("PAYMENT_FAIL_CHANCE", 0.25))),
        starting_credits=max(0, _get_int("STARTING_CREDITS", 0)),
    )


def ensure_dirs() -> None:
    """Создаёт служебные каталоги, если их нет."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
