"""Статус сети (динамическая имитация)."""
from __future__ import annotations

from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts


async def show_network(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    now = datetime.now()
    nodes = 126 + now.minute % 3
    latency = 8 + now.second % 20
    queue = now.second % 40
    text = texts.network_text(nodes, 128, latency, queue, "v2.4.1")
    keyboard = keyboards.network_kb()

    query = update.callback_query
    if query is not None:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
    elif update.message is not None:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)


async def refresh_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is not None:
        await query.answer("Обновлено")
    await show_network(update, context)
