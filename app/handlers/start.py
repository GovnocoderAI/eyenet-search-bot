"""/start, меню и навигация по кнопкам."""
from __future__ import annotations

import logging
from datetime import date, timedelta

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts

logger = logging.getLogger(__name__)


def updated_date() -> str:
    """Дата «последнего обновления базы» — 3–5 дней назад, стабильна в течение дня."""
    today = date.today()
    shifted = today - timedelta(days=3 + today.day % 3)
    return shifted.strftime("%d.%m.%Y")


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.message
    if user is None or message is None:
        return

    settings = context.application.bot_data["settings"]
    db = context.application.bot_data["db"]
    db.register_user(user.id)

    if context.args:
        payload = context.args[0]
        if payload.startswith("ref"):
            await message.reply_text(texts.REFERRAL_GREETING, parse_mode="HTML")

    await message.reply_text(
        texts.start_text(settings.service_name, updated_date()),
        reply_markup=keyboards.main_menu(),
        parse_mode="HTML",
    )


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return

    data = query.data or ""
    await query.answer()

    if data == "menu:search":
        context.user_data["awaiting_query"] = True
        await query.edit_message_text(
            texts.SEARCH_PROMPT,
            parse_mode="HTML",
            reply_markup=keyboards.search_prompt_kb(),
        )
    elif data == "menu:profile":
        from app.handlers.profile import show_profile

        await show_profile(update, context)
    elif data == "menu:premium":
        from app.handlers.premium import show_premium

        await show_premium(update, context)
    elif data == "menu:help":
        await query.edit_message_text(
            texts.HELP_TEXT,
            parse_mode="HTML",
            reply_markup=keyboards.back_menu(),
        )
    elif data == "menu:back":
        settings = context.application.bot_data["settings"]
        context.user_data["awaiting_query"] = False
        await query.edit_message_text(
            texts.start_text(settings.service_name, updated_date()),
            parse_mode="HTML",
            reply_markup=keyboards.main_menu(),
        )
