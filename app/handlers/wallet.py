"""Кошелёк: баланс, Premium и последние счета."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts


async def show_wallet(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None:
        return
    db = context.application.bot_data["db"]
    profile = db.get_profile(user.id)
    invoices = db.list_invoices(user.id, 10)
    text = texts.wallet_text(profile, invoices)

    query = update.callback_query
    if query is not None:
        await query.edit_message_text(
            text, parse_mode="HTML", reply_markup=keyboards.wallet_kb()
        )
    elif update.message is not None:
        await update.message.reply_text(
            text, parse_mode="HTML", reply_markup=keyboards.wallet_kb()
        )
