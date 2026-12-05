"""История отчётов пользователя."""
from __future__ import annotations

import json

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.handlers.common import safe_edit
from app.services.render import render_report


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None:
        return
    db = context.application.bot_data["db"]
    settings = context.application.bot_data["settings"]
    items = db.list_reports(user.id, settings.history_limit)

    query = update.callback_query
    if query is not None:
        if not items:
            await query.edit_message_text(
                texts.NO_REPORTS, parse_mode="HTML", reply_markup=keyboards.back_menu()
            )
        else:
            await query.edit_message_text(
                texts.history_text(items),
                parse_mode="HTML",
                reply_markup=keyboards.history_kb(items),
            )
    elif update.message is not None:
        if not items:
            await update.message.reply_text(
                texts.NO_REPORTS, parse_mode="HTML", reply_markup=keyboards.back_menu()
            )
        else:
            await update.message.reply_text(
                texts.history_text(items),
                parse_mode="HTML",
                reply_markup=keyboards.history_kb(items),
            )


async def open_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
    await query.answer()

    payload = json.loads(row["payload"])
    profile = db.get_profile(user.id)
    text = render_report(
        row["report_id"],
        payload,
        revealed=bool(row["revealed"]),
        premium=profile["premium"],
        created_at=str(row["created_at"])[:16].replace("T", " "),
    )
    locked = len(payload.get("locked") or [])
    if query.message is not None:
        await safe_edit(
            query.message,
            text,
            keyboards.after_report_kb(seq, locked, profile["premium"]),
        )
