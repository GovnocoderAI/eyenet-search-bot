"""Анимация процесса: редактирование одного сообщения несколько раз."""
from __future__ import annotations

import asyncio
import logging
import random

from telegram import Message
from telegram.error import BadRequest, RetryAfter

logger = logging.getLogger(__name__)


def _search_stages(rng: random.Random) -> list[str]:
    duration = rng.uniform(5.8, 9.2)
    midpoint = rng.randint(18, 30)
    return [
        "⏳ Подключение к узлам...",
        "🔗 Установлено соединение с 12 узлами",
        "🔎 Проверка источников: 12/47",
        f"🔎 Проверка источников: {midpoint}/47",
        "📂 Совпадения: 3",
        "🧩 Сопоставление данных...",
        "🛡 Верификация записей...",
        f"✅ Готово за {duration:.1f} сек",
    ]


def _stages(mode: str, rng: random.Random) -> list[str]:
    duration = rng.uniform(3.4, 7.8)
    if mode == "deanon":
        return [
            "⏳ Сбор профилей...",
            f"🕸 Связывание аккаунтов: {rng.randint(3, 11)}",
            "🧬 Сопоставление личности...",
            f"✅ Связка готова за {duration:.1f} сек",
        ]
    if mode == "link":
        return [
            "⏳ Запрос WHOIS...",
            "🌐 Проверка DNS и SSL...",
            f"🔎 Поиск упоминаний: {rng.randint(3, 40)}",
            f"✅ Готово за {duration:.1f} сек",
        ]
    if mode == "photo":
        return [
            "🖼 Индексация изображения...",
            "🧑 Поиск лиц и сцен...",
            f"🎯 Сверка с профилями: {rng.randint(2, 12)}",
            f"✅ Готово за {duration:.1f} сек",
        ]
    if mode == "file":
        return [
            "📄 Чтение файла...",
            "🧩 Извлечение сущностей...",
            "🔎 Сверка с базами...",
            f"✅ Готово за {duration:.1f} сек",
        ]
    return _search_stages(rng)


async def _safe_edit(message: Message, text: str) -> None:
    try:
        await message.edit_text(text, parse_mode="HTML")
    except BadRequest as exc:
        if "not modified" not in str(exc).lower():
            raise
    except RetryAfter as exc:
        await asyncio.sleep(exc.retry_after)
        try:
            await message.edit_text(text, parse_mode="HTML")
        except BadRequest:
            pass


async def run_animation(message: Message, mode: str = "search") -> None:
    """Проигрывает последовательность статусов в одном сообщении."""
    rng = random.Random()
    stages = _stages(mode, rng)
    for index, stage in enumerate(stages):
        if index:
            await asyncio.sleep(rng.uniform(0.6, 1.5))
        try:
            await _safe_edit(message, stage)
        except Exception:  # noqa: BLE001 - не роняем поток из-за анимации
            logger.exception("Не удалось обновить анимацию (%s)", mode)
            return


async def run_search_animation(message: Message) -> None:
    await run_animation(message, "search")
