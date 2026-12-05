"""/start, главное меню и навигация."""
from __future__ import annotations

import logging
from datetime import date, timedelta

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts

logger = logging.getLogger(__name__)


def updated_date() -> str:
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
    context.user_data["awaiting"] = None

    if context.args:
        payload = context.args[0]
        if payload.startswith("ref"):
            try:
                referrer_id = int(payload[3:])
            except ValueError:
                referrer_id = 0
            if referrer_id and db.add_referral(referrer_id, user.id):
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
        context.user_data["awaiting"] = "query"
        await query.edit_message_text(
            texts.SEARCH_PROMPT,
            parse_mode="HTML",
            reply_markup=keyboards.search_prompt_kb(),
        )
    elif data == "menu:tools":
        context.user_data["awaiting"] = None
        await query.edit_message_text(
            texts.MENU_TOOLS, parse_mode="HTML", reply_markup=keyboards.menu_tools_kb()
        )
    elif data == "menu:shop":
        from app.handlers.shop import show_shop

        await show_shop(update, context)
    elif data == "menu:history":
        from app.handlers.history import show_history

        await show_history(update, context)
    elif data == "menu:wallet":
        from app.handlers.wallet import show_wallet

        await show_wallet(update, context)
    elif data == "menu:profile":
        from app.handlers.profile import show_profile

        await show_profile(update, context)
    elif data == "menu:referrals":
        from app.handlers.referrals import show_referrals

        await show_referrals(update, context)
    elif data == "menu:network":
        from app.handlers.network import show_network

        await show_network(update, context)
    elif data == "menu:help":
        await query.edit_message_text(
            texts.HELP_TEXT, parse_mode="HTML", reply_markup=keyboards.back_menu()
        )
    elif data == "menu:back":
        settings = context.application.bot_data["settings"]
        context.user_data["awaiting"] = None
        await query.edit_message_text(
            texts.start_text(settings.service_name, updated_date()),
            parse_mode="HTML",
            reply_markup=keyboards.main_menu(),
        )
