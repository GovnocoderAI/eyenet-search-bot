"""Premium: тарифы и имитация платёжного шлюза (оплата не проходит)."""
from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.error import BadRequest, RetryAfter
from telegram.ext import ContextTypes

from app import keyboards, texts

logger = logging.getLogger(__name__)

PLANS = {
    "1": "1 день — 149 ₽",
    "7": "7 дней — 490 ₽",
    "forever": "Навсегда — 1990 ₽",
}


async def _edit(query, text: str, keyboard=None) -> None:
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
    except BadRequest as exc:
        if "not modified" not in str(exc).lower():
            logger.warning("edit failed: %s", exc)
    except RetryAfter as exc:
        await asyncio.sleep(exc.retry_after)
        try:
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
        except BadRequest:
            pass


async def show_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = keyboards.premium_kb()
    query = update.callback_query
    if query is not None:
        await query.edit_message_text(
            texts.PREMIUM_TARIFFS, parse_mode="HTML", reply_markup=keyboard
        )
    elif update.message is not None:
        await update.message.reply_text(
            texts.PREMIUM_TARIFFS, parse_mode="HTML", reply_markup=keyboard
        )


async def plan_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()

    db = context.application.bot_data["db"]
    db.increment_counter("premium_clicks")

    plan = (query.data or "").rsplit(":", 1)[-1]
    plan_name = PLANS.get(plan, "Premium")

    await _edit(query, texts.premium_invoice(plan_name, "⏳ Создание счёта..."))
    await asyncio.sleep(1.2)
    await _edit(query, texts.premium_invoice(plan_name, "🔗 Подключение к платёжному шлюзу..."))
    await asyncio.sleep(1.4)
    await _edit(query, texts.PREMIUM_FAIL, keyboards.premium_fail_kb())


async def retry_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()

    await _edit(query, "💳 Повторное подключение к платёжному шлюзу...")
    await asyncio.sleep(1.3)
    await _edit(query, texts.PREMIUM_FAIL, keyboards.premium_fail_kb())
