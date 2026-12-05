"""Инструменты: меню и выбор модуля."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts

_PROMPTS = {
    "tools:deanon": ("deanon", texts.DEANON_PROMPT),
    "tools:link": ("link", texts.LINK_PROMPT),
    "tools:photo": ("photo", texts.PHOTO_PROMPT),
    "tools:file": ("file", texts.FILE_PROMPT),
}


async def tool_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()

    entry = _PROMPTS.get(query.data or "")
    if entry is None:
        return
    mode, prompt = entry
    context.user_data["awaiting"] = mode
    await query.edit_message_text(
        prompt, parse_mode="HTML", reply_markup=keyboards.search_prompt_kb()
    )
