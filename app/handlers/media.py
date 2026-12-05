"""Обработка фото и текстовых файлов."""
from __future__ import annotations

import logging
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from app import keyboards, texts
from app.handlers.common import guard_quota, persist_and_text, safe_edit
from app.services.animation import run_animation
from app.services.fileanalysis import build_file_report
from app.services.photo import build_photo

logger = logging.getLogger(__name__)

_ALLOWED_EXT = {".txt", ".csv", ".log", ".tsv", ".md"}


def _decode(raw: bytes) -> str:
    for encoding in ("utf-8", "cp1251"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    user = update.effective_user
    if message is None or user is None or not message.photo:
        return
    if context.user_data.get("awaiting") != "photo":
        return

    if not await guard_quota(update, context):
        return
    context.user_data["awaiting"] = None
    photo = message.photo[-1]
    status = await message.reply_text("🖼 Индексация изображения...", parse_mode="HTML")

    try:
        await run_animation(status, "photo")
        report = build_photo(photo.file_unique_id, photo.file_size, photo.width, photo.height)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка фото-движка")
        await status.edit_text(
            texts.PHOTO_INVALID, parse_mode="HTML", reply_markup=keyboards.back_menu()
        )
        return

    db = context.application.bot_data["db"]
    seq, text, locked, premium = persist_and_text(db, user.id, report)
    await safe_edit(status, text, keyboards.after_report_kb(seq, locked, premium))


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    user = update.effective_user
    if message is None or user is None or message.document is None:
        return
    if context.user_data.get("awaiting") != "file":
        return

    settings = context.application.bot_data["settings"]
    document = message.document
    name = document.file_name or "file.txt"
    extension = Path(name).suffix.lower()
    max_bytes = settings.max_file_kb * 1024

    if extension not in _ALLOWED_EXT or (document.file_size or 0) > max_bytes:
        await message.reply_text(
            texts.FILE_INVALID, parse_mode="HTML", reply_markup=keyboards.back_menu()
        )
        return

    if not await guard_quota(update, context):
        return
    context.user_data["awaiting"] = None
    status = await message.reply_text("📄 Чтение файла...", parse_mode="HTML")

    try:
        tg_file = await document.get_file()
        data = bytes(await tg_file.download_as_bytearray())
        if len(data) > max_bytes or b"\x00" in data[:4096]:
            raise ValueError("binary or too large")
        content = _decode(data)
    except Exception:  # noqa: BLE001
        logger.exception("Не удалось прочитать файл %s", name)
        await status.edit_text(
            texts.FILE_INVALID, parse_mode="HTML", reply_markup=keyboards.back_menu()
        )
        return

    try:
        await run_animation(status, "file")
        report = build_file_report(name, len(data), content)
    except Exception:  # noqa: BLE001
        logger.exception("Ошибка анализа файла %s", name)
        await status.edit_text(
            texts.FILE_INVALID, parse_mode="HTML", reply_markup=keyboards.back_menu()
        )
        return

    db = context.application.bot_data["db"]
    seq, text, locked, premium = persist_and_text(db, user.id, report)
    await safe_edit(status, text, keyboards.after_report_kb(seq, locked, premium))
