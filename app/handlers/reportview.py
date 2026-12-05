"""Разблокировка скрытых полей отчёта за кредиты."""
from __future__ import annotations

import json
import logging

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.handlers.common import safe_edit
from app.services.render import render_report

logger = logging.getLogger(__name__)


async def unlock_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    try:
        seq = int((query.data or "").rsplit(":", 1)[-1])
    except ValueError:
        await query.answer()
        return

    db = context.application.bot_data["db"]
    row = db.get_report(user.id, seq)
    if row is None:
        await query.answer("Отчёт не найден", show_alert=True)
        return

    payload = json.loads(row["payload"])
    locked = len(payload.get("locked") or [])
    profile = db.get_profile(user.id)
    created_at = str(row["created_at"])[:16].replace("T", " ")

    if profile["premium"] or row["revealed"]:
        await query.answer("Уже открыто")
        text = render_report(
            row["report_id"],
            payload,
            revealed=True,
            premium=profile["premium"],
            created_at=created_at,
        )
        if query.message is not None:
            await safe_edit(query.message, text, keyboards.after_report_kb(seq, 0, True))
        return

    if locked == 0:
        await query.answer("Нет скрытых полей")
        return

    if not db.spend_credits(user.id, locked):
        await query.answer("Недостаточно кредитов", show_alert=True)
        if query.message is not None:
            await query.message.reply_text(
                texts.INSUFFICIENT_CREDITS,
                parse_mode="HTML",
                reply_markup=keyboards.insufficient_credits_kb(),
            )
        return

    db.set_report_revealed(user.id, seq)
    await query.answer("Открыто")
    text = render_report(
        row["report_id"],
        payload,
        revealed=True,
        premium=False,
        created_at=created_at,
    )
    if query.message is not None:
        await safe_edit(query.message, text, keyboards.after_report_kb(seq, 0, False))
