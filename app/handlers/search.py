"""Обработка текстовых запросов: поиск, деанон, ссылки."""
from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.handlers.common import guard_quota, persist_and_text, safe_edit
from app.services.animation import run_animation
from app.services.detector import QueryType, detect, detect_link
from app.services.deanon import build_deanon
from app.services.generator import build_report
from app.services.linksearch import build_link

logger = logging.getLogger(__name__)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    user = update.effective_user
    if message is None or user is None or not message.text:
        return

    mode = context.user_data.get("awaiting")
    if mode == "query":
        await _search(update, context, message.text)
    elif mode == "deanon":
        await _deanon(update, context, message.text)
    elif mode == "link":
        await _link(update, context, message.text)


async def _finish(update: Update, context: ContextTypes.DEFAULT_TYPE, status, report, mode: str) -> None:
    db = context.application.bot_data["db"]
    user = update.effective_user
    seq, text, locked, premium = persist_and_text(db, user.id, report)
    keyboard = keyboards.after_report_kb(seq, locked, premium)
    await safe_edit(status, text, keyboard)


async def _search(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    message = update.message
    detection = detect(text)
    if detection.kind is QueryType.UNKNOWN:
        await message.reply_text(
            texts.SEARCH_INVALID, parse_mode="HTML", reply_markup=keyboards.search_prompt_kb()
        )
        return

    if not await guard_quota(update, context):
        return
    context.user_data["awaiting"] = None
    status = await message.reply_text("⏳ Инициализация поиска...", parse_mode="HTML")

    try:
        await run_animation(status, "search")
        report = build_report(detection)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка поиска для %r", text)
        await status.edit_text(
            "⚠️ Не удалось сформировать отчёт. Попробуйте позже.",
            parse_mode="HTML",
            reply_markup=keyboards.back_menu(),
        )
        return

    await _finish(update, context, status, report, "search")


async def _deanon(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    message = update.message
    if not await guard_quota(update, context):
        return
    context.user_data["awaiting"] = None
    status = await message.reply_text("⏳ Сбор профилей...", parse_mode="HTML")

    try:
        await run_animation(status, "deanon")
        report = build_deanon(text)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка деанона для %r", text)
        await status.edit_text(
            "⚠️ Не удалось построить связку. Попробуйте позже.",
            parse_mode="HTML",
            reply_markup=keyboards.back_menu(),
        )
        return

    await _finish(update, context, status, report, "deanon")


async def _link(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    message = update.message
    detection = detect_link(text)
    if detection.kind is not QueryType.URL:
        await message.reply_text(
            texts.LINK_INVALID, parse_mode="HTML", reply_markup=keyboards.search_prompt_kb()
        )
        return

    if not await guard_quota(update, context):
        return
    context.user_data["awaiting"] = None
    status = await message.reply_text("⏳ Запрос WHOIS...", parse_mode="HTML")

    try:
        await run_animation(status, "link")
        report = build_link(detection)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка анализа ссылки %r", text)
        await status.edit_text(
            "⚠️ Не удалось проанализировать ссылку. Попробуйте позже.",
            parse_mode="HTML",
            reply_markup=keyboards.back_menu(),
        )
        return

    await _finish(update, context, status, report, "link")
