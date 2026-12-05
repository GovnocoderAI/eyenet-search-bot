"""Обработка запросов: детекция, лимиты, анимация, отчёт."""
from __future__ import annotations

import logging

from telegram import Update
from telegram.error import BadRequest, RetryAfter
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.db import format_until_reset, seconds_until_reset
from app.services.animation import run_search_animation
from app.services.detector import QueryType, detect
from app.services.generator import generate_report

logger = logging.getLogger(__name__)


async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    user = update.effective_user
    if message is None or user is None or not message.text:
        return
    if not context.user_data.get("awaiting_query"):
        return

    settings = context.application.bot_data["settings"]
    db = context.application.bot_data["db"]
    db.register_user(user.id)

    detection = detect(message.text)
    if detection.kind is QueryType.UNKNOWN:
        await message.reply_text(
            texts.SEARCH_INVALID,
            parse_mode="HTML",
            reply_markup=keyboards.search_prompt_kb(),
        )
        return

    used, _first_seen = db.get_usage(user.id)
    if used >= settings.free_requests:
        context.user_data["awaiting_query"] = False
        reset = format_until_reset(seconds_until_reset())
        await message.reply_text(
            texts.limit_text(used, settings.free_requests, reset),
            parse_mode="HTML",
            reply_markup=keyboards.limit_kb(),
        )
        return

    context.user_data["awaiting_query"] = False
    status = await message.reply_text("⏳ Инициализация поиска...", parse_mode="HTML")

    try:
        await run_search_animation(status)
        report = generate_report(detection)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка формирования отчёта для %r", message.text)
        await status.edit_text(
            "⚠️ Не удалось сформировать отчёт. Попробуйте ещё раз позже.",
            parse_mode="HTML",
            reply_markup=keyboards.back_menu(),
        )
        return

    db.consume_request(user.id)
    try:
        await status.edit_text(
            report.text,
            parse_mode="HTML",
            reply_markup=keyboards.after_report_kb(),
        )
    except BadRequest:
        await message.reply_text(
            report.text,
            parse_mode="HTML",
            reply_markup=keyboards.after_report_kb(),
        )
    except RetryAfter as exc:
        import asyncio

        await asyncio.sleep(exc.retry_after)
        await status.edit_text(
            report.text,
            parse_mode="HTML",
            reply_markup=keyboards.after_report_kb(),
        )
