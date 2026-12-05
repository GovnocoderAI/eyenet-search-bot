#!/usr/bin/env python3
"""Установщик окружения EyeNet Search: проверка Python, .venv, зависимости."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MIN_PYTHON = (3, 10)
TOTAL_STEPS = 4


def detect_platform() -> str:
    if sys.platform.startswith("win"):
        return "Windows"
    if "com.termux" in os.environ.get("PREFIX", ""):
        return "Termux"
    return "Linux"


def venv_dir() -> Path:
    return BASE_DIR / ".venv"


def venv_python() -> Path:
    if sys.platform.startswith("win"):
        return venv_dir() / "Scripts" / "python.exe"
    return venv_dir() / "bin" / "python"


def _step(index: int, text: str) -> None:
    print(f"[{index}/{TOTAL_STEPS}] {text}", end=" ", flush=True)


def main() -> int:
    _step(1, "Проверка Python...")
    if sys.version_info < MIN_PYTHON:
        print("ОШИБКА")
        print(
            f"Нужен Python >= {MIN_PYTHON[0]}.{MIN_PYTHON[1]}, "
            f"найден {sys.version.split()[0]}."
        )
        return 1
    print("OK")

    _step(2, "Определение платформы...")
    platform = detect_platform()
    print(f"OK ({platform})")

    _step(3, "Создание виртуального окружения...")
    py = venv_python()
    if py.exists():
        print("OK (уже существует)")
    else:
        try:
            subprocess.check_call([sys.executable, "-m", "venv", str(venv_dir())])
        except subprocess.CalledProcessError as exc:
            print("ОШИБКА")
            print(f"Не удалось создать .venv: {exc}")
            return 1
        print("OK")

    _step(4, "Установка зависимостей...")
    try:
        subprocess.check_call(
            [str(py), "-m", "pip", "install", "-r", str(BASE_DIR / "requirements.txt")]
        )
    except subprocess.CalledProcessError as exc:
        print("ОШИБКА")
        print(f"pip install завершился с кодом {exc.returncode}.")
        return 1
    (BASE_DIR / "data").mkdir(exist_ok=True)
    (BASE_DIR / "logs").mkdir(exist_ok=True)
    print("OK")

    print()
    print("Готово! Теперь запусти: python setup.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
