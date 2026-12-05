"""Профиль пользователя."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None:
        return

    db = context.application.bot_data["db"]
    settings = context.application.bot_data["settings"]
    profile = db.get_profile(user.id)
    bot_username = context.bot.username or "your_bot"
    referral = f"https://t.me/{bot_username}?start=ref{user.id}"

    text = texts.profile_text(profile, settings.free_requests, referral)
    keyboard = keyboards.back_menu()

    query = update.callback_query
    if query is not None:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
    elif update.message is not None:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)
