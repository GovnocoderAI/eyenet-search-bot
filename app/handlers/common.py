"""Общие помощники хендлеров: квоты, сохранение и безопасное редактирование."""
from __future__ import annotations

import asyncio
import json
import logging
import re

from telegram import InlineKeyboardMarkup, Message, Update
from telegram.error import BadRequest, RetryAfter
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.db import format_until_reset, msk_now, seconds_until_reset
from app.services.render import render_report

logger = logging.getLogger(__name__)


async def guard_quota(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Проверяет дневной лимит. True — можно продолжать (списание уже сделано)."""
    user = update.effective_user
    if user is None:
        return False

    db = context.application.bot_data["db"]
    settings = context.application.bot_data["settings"]
    db.register_user(user.id)

    if db.is_premium(user.id):
        db.increment_counter("total_requests")
        return True

    used, _ = db.get_usage(user.id)
    if used >= settings.free_requests:
        reset = format_until_reset(seconds_until_reset())
        limit = texts.limit_text(used, settings.free_requests, reset)
        if update.message is not None:
            await update.message.reply_text(
                limit, parse_mode="HTML", reply_markup=keyboards.limit_kb()
            )
        elif update.callback_query is not None:
            await update.callback_query.edit_message_text(
                limit, parse_mode="HTML", reply_markup=keyboards.limit_kb()
            )
        return False

    db.consume_request(user.id)
    return True


def persist_and_text(db, user_id: int, report) -> tuple[int, str, int, bool]:
    """Сохраняет отчёт и возвращает (seq, text, число скрытых полей, premium)."""
    payload_json = json.dumps(report.payload, ensure_ascii=False)
    preview = re.sub(r"<[^>]+>", "", str(report.payload.get("header", ""))).strip()[:80]
    seq, report_id = db.create_report(
        user_id,
        str(report.payload.get("kind", "custom")),
        preview,
        payload_json,
        report.risk,
        report.confidence,
        report.total_found,
        report.checksum,
    )
    profile = db.get_profile(user_id)
    text = render_report(
        report_id,
        report.payload,
        premium=profile["premium"],
        created_at=msk_now().strftime("%d.%m.%Y %H:%M"),
    )
    return seq, text, len(report.payload.get("locked") or []), profile["premium"]


async def safe_edit(
    message: Message, text: str, keyboard: InlineKeyboardMarkup | None = None
) -> None:
    try:
        await message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
    except BadRequest as exc:
        if "not modified" in str(exc).lower():
            return
        try:
            await message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)
        except Exception:  # noqa: BLE001
            logger.exception("Не удалось отправить отчёт")
    except RetryAfter as exc:
        await asyncio.sleep(exc.retry_after)
        try:
            await message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
        except Exception:  # noqa: BLE001
            logger.exception("Не удалось отправить отчёт после RetryAfter")
