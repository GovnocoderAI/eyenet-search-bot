"""Анимация поиска: редактирование одного сообщения несколько раз."""
from __future__ import annotations

import asyncio
import logging
import random

from telegram import Message
from telegram.error import BadRequest, RetryAfter

logger = logging.getLogger(__name__)


def _stages(rng: random.Random) -> tuple[list[str], float]:
    duration = rng.uniform(5.8, 9.2)
    midpoint = rng.randint(18, 30)
    return (
        [
            "⏳ Подключение к узлам...",
            "🔗 Установлено соединение с 12 узлами",
            "🔎 Проверка источников: 12/47",
            f"🔎 Проверка источников: {midpoint}/47",
            "📂 Совпадения: 3",
            "🧩 Сопоставление данных...",
            "🛡 Верификация записей...",
            f"✅ Готово за {duration:.1f} сек",
        ],
        duration,
    )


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


async def run_search_animation(message: Message) -> None:
    """Проигрывает последовательность статусов в одном сообщении."""
    rng = random.Random()
    stages, _ = _stages(rng)
    for index, stage in enumerate(stages):
        if index:
            await asyncio.sleep(rng.uniform(0.6, 1.5))
        try:
            await _safe_edit(message, stage)
        except Exception:  # noqa: BLE001 - не роняем поиск из-за анимации
            logger.exception("Не удалось обновить анимацию поиска")
            return
