"""Магазин и имитация оплаты (Stars / крипта). Реальных платежей нет."""
from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.error import BadRequest, RetryAfter
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.db import msk_now, parse_dt
from app.services import payments

logger = logging.getLogger(__name__)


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


async def show_shop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is not None:
        await query.edit_message_text(
            texts.SHOP_TEXT, parse_mode="HTML", reply_markup=keyboards.shop_kb()
        )
    elif update.message is not None:
        await update.message.reply_text(
            texts.SHOP_TEXT, parse_mode="HTML", reply_markup=keyboards.shop_kb()
        )


async def view_product(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    product_id = (query.data or "").rsplit(":", 1)[-1]
    product = payments.PRODUCTS.get(product_id)
    if product is None:
        return
    text = texts.product_text(product_id, product["title"], product["rub"], product["stars"])
    await _edit(query, text, keyboards.product_kb(product_id))


async def pay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    parts = (query.data or "").split(":")
    if len(parts) != 4:
        await query.answer()
        return
    product_id, method = parts[2], parts[3]
    if product_id not in payments.PRODUCTS or method not in payments.METHOD_LABELS:
        await query.answer()
        return

    await query.answer()
    db = context.application.bot_data["db"]
    db.increment_counter("premium_clicks")
    data = payments.build_invoice(product_id, method)
    seq = db.create_invoice(user.id, data)
    await _edit(query, texts.invoice_text(seq, data), keyboards.invoice_kb(seq))


async def check_payment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
    settings = context.application.bot_data["settings"]
    row = db.get_invoice(seq)
    if row is None or int(row["user_id"]) != user.id:
        await query.answer("Счёт не найден", show_alert=True)
        return
    if row["status"] == "success":
        await query.answer("Счёт уже оплачен")
        return

    created = parse_dt(row["created_at"])
    elapsed = (msk_now() - created).total_seconds() if created else 0.0
    attempts = db.bump_invoice_attempt(seq)

    success_chance = payments.effective_success_chance(
        settings.payment_success_chance, elapsed, attempts
    )
    fail_chance = payments.effective_fail_chance(
        settings.payment_fail_chance, elapsed
    )
    outcome = payments.roll_outcome(success_chance, fail_chance)
    await query.answer()

    if outcome == "pending":
        db.update_invoice_status(seq, "pending")
        await _edit(query, texts.PAYMENT_PENDING, keyboards.payment_result_kb(seq, False))
        return
    if outcome == "failed":
        db.update_invoice_status(seq, "failed")
        await _edit(query, texts.PAYMENT_FAILED, keyboards.payment_result_kb(seq, False))
        return

    db.update_invoice_status(seq, "success")
    db.increment_counter("payments_success")
    reward = payments.reward_for(row["item_id"])
    if "credits" in reward:
        balance = db.add_credits(user.id, int(reward["credits"]))
        reward_line = (
            f"💠 Начислено: <b>{reward['credits']}</b> кредитов. "
            f"Баланс: <b>{balance}</b>"
        )
    else:
        days = int(reward["premium_days"])
        db.set_premium_days(user.id, days)
        reward_line = (
            "💎 <b>Premium активирован навсегда</b>"
            if days < 0
            else f"💎 <b>Premium активирован на {days} дн.</b>"
        )
    await _edit(
        query,
        texts.payment_success_text(row["item_title"], reward_line),
        keyboards.payment_result_kb(seq, True),
    )
