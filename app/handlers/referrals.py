"""Реферальная программа."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts


async def show_referrals(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None:
        return
    db = context.application.bot_data["db"]
    profile = db.get_profile(user.id)
    bot_username = context.bot.username or "your_bot"
    link = f"https://t.me/{bot_username}?start=ref{user.id}"
    text = texts.referrals_text(link, profile["referred_count"])
    keyboard = keyboards.referrals_kb(link)

    query = update.callback_query
    if query is not None:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
    elif update.message is not None:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)
