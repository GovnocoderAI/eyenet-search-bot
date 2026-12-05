#!/usr/bin/env python3
# Это мастер настройки, а не скрипт setuptools.
"""Интерактивная первичная настройка: BOT_TOKEN, ADMIN_ID, лимит, название."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
TOKEN_RE = re.compile(r"^\d+:[\w-]{35,}$")
DEFAULT_SERVICE = "🛰 EyeNet Search"


def prompt(text: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        value = input(f"{text}{suffix}: ").strip()
        if not value and default is not None:
            return default
        if value:
            return value
        print("Значение не может быть пустым.")


def check_token(token: str) -> tuple[str | None, str | None]:
    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        with urllib.request.urlopen(url, timeout=15) as response:
            data = json.load(response)
    except urllib.error.HTTPError:
        return None, "Telegram отклонил токен (HTTP-ошибка)."
    except Exception as exc:  # noqa: BLE001
        return None, f"Не удалось связаться с Telegram: {exc}"
    if not data.get("ok"):
        return None, "Telegram вернул ошибку: " + str(data.get("description", "неизвестно"))
    return data["result"].get("username"), None


def write_env(values: dict[str, str | int]) -> None:
    service = str(values["SERVICE_NAME"]).replace('"', "'")
    lines = [
        "# Сгенерировано setup.py",
        f"BOT_TOKEN={values['BOT_TOKEN']}",
        f"ADMIN_ID={values['ADMIN_ID']}",
        f"FREE_REQUESTS={values['FREE_REQUESTS']}",
        f'SERVICE_NAME="{service}"',
        "",
    ]
    ENV_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    print("=== EyeNet Search: мастер настройки ===")
    if ENV_PATH.exists():
        answer = input(".env уже существует. Перезаписать? [y/N]: ").strip().lower()
        if answer not in ("y", "yes", "д", "да"):
            print("Настройка отменена.")
            return 0

    while True:
        token = prompt("BOT_TOKEN")
        if not TOKEN_RE.match(token):
            print("Неверный формат токена. Пример: 123456789:AA... (не короче 35 символов).")
            continue
        username, error = check_token(token)
        if error:
            print("Ошибка проверки:", error)
            again = input("Ввести токен заново? [Y/n]: ").strip().lower()
            if again in ("", "y", "yes", "д", "да"):
                continue
            return 1
        print(f"Токен действителен. Бот: @{username}")
        break

    while True:
        try:
            admin_id = int(prompt("ADMIN_ID (число)"))
            if admin_id > 0:
                break
        except ValueError:
            pass
        print("ADMIN_ID должен быть положительным числом.")

    while True:
        try:
            free_requests = int(prompt("Бесплатных запросов в сутки", "3"))
            if free_requests > 0:
                break
        except ValueError:
            pass
        print("Нужно положительное число.")

    service_name = prompt("Название сервиса", DEFAULT_SERVICE)

    write_env(
        {
            "BOT_TOKEN": token,
            "ADMIN_ID": admin_id,
            "FREE_REQUESTS": free_requests,
            "SERVICE_NAME": service_name,
        }
    )
    print(f"\nКонфигурация сохранена в {ENV_PATH}")

    run_now = input("Запустить бота сейчас? [y/N]: ").strip().lower()
    if run_now in ("y", "yes", "д", "да"):
        subprocess.call([sys.executable, str(BASE_DIR / "main.py")])
    else:
        print("Запуск позже: run.bat (Windows) или ./run.sh (Termux/Linux).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
