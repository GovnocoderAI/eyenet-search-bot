"""Скрытые админ-команды. Доступны только ADMIN_ID, иначе молча игнорируются."""
from __future__ import annotations

from urllib.parse import quote

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts


def _is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    settings = context.application.bot_data["settings"]
    return user is not None and user.id == settings.admin_id and settings.admin_id != 0


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_admin(update, context):
        return
    db = context.application.bot_data["db"]
    stats = db.get_stats()
    if update.message is not None:
        await update.message.reply_text(
            texts.stats_text(
                stats["users"],
                stats["total_requests"],
                stats["premium_clicks"],
            ),
            parse_mode="HTML",
        )


async def cmd_newyear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_admin(update, context):
        return
    share_url = "https://t.me/share/url?text=" + quote(texts.NEWYEAR_SHARE)
    if update.message is not None:
        await update.message.reply_text(
            texts.NEWYEAR_TEXT,
            parse_mode="HTML",
            reply_markup=keyboards.newyear_kb(share_url),
        )
