"""Точка входа EyeNet Search. При необходимости перезапускается в .venv."""
from __future__ import annotations

import logging
import os
import subprocess
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _in_venv() -> bool:
    return sys.prefix != getattr(sys, "base_prefix", sys.prefix)


def _reexec_in_venv() -> None:
    if _in_venv():
        return
    candidate = BASE_DIR / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if candidate.exists():
        try:
            result = subprocess.run(
                [str(candidate), str(Path(__file__).resolve()), *sys.argv[1:]]
            )
            sys.exit(result.returncode)
        except OSError:
            logging.getLogger(__name__).warning(
                "Не удалось перезапуститься в .venv, продолжаю текущим интерпретатором"
            )


def _setup_logging(log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )
    file_handler = RotatingFileHandler(
        log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(file_handler)
    root.addHandler(stream_handler)

    # httpx/httpcore логируют полный URL запроса, а в нём есть токен бота.
    # Поднимаем порог, чтобы секрет не попадал в логи.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


async def _error_handler(update, context) -> None:
    """Логируем ошибки обработки, не давая боту упасть."""
    logging.getLogger(__name__).error(
        "Ошибка обработки апдейта", exc_info=context.error
    )


def main() -> int:
    _reexec_in_venv()

    from app.config import ensure_dirs, load_settings
    from app.db import Database

    ensure_dirs()
    settings = load_settings()
    _setup_logging(settings.log_path)
    logger = logging.getLogger(__name__)

    if not settings.bot_token:
        logger.error("BOT_TOKEN не задан")
        print("BOT_TOKEN не задан. Запустите: python setup.py")
        return 1

    from telegram import Update
    from telegram.ext import (
        Application,
        CallbackQueryHandler,
        CommandHandler,
        MessageHandler,
        filters,
    )

    from app.handlers import (
        admin,
        history,
        media,
        network,
        reportview,
        search,
        shop,
        start,
        tools,
    )

    db = Database(settings.database_path)

    application = Application.builder().token(settings.bot_token).build()
    application.bot_data["settings"] = settings
    application.bot_data["db"] = db

    application.add_handler(CommandHandler("start", start.cmd_start))
    application.add_handler(CommandHandler("stats", admin.cmd_stats))
    application.add_handler(CommandHandler("newyear", admin.cmd_newyear))

    application.add_handler(CallbackQueryHandler(start.menu_callback, pattern=r"^menu:"))
    application.add_handler(CallbackQueryHandler(tools.tool_callback, pattern=r"^tools:"))
    application.add_handler(
        CallbackQueryHandler(shop.view_product, pattern=r"^shop:view:")
    )
    application.add_handler(CallbackQueryHandler(shop.pay, pattern=r"^shop:pay:"))
    application.add_handler(
        CallbackQueryHandler(shop.check_payment, pattern=r"^pay:check:")
    )
    application.add_handler(
        CallbackQueryHandler(history.open_report, pattern=r"^hist:open:")
    )
    application.add_handler(
        CallbackQueryHandler(reportview.unlock_callback, pattern=r"^rep:unlock:")
    )
    application.add_handler(
        CallbackQueryHandler(network.refresh_callback, pattern=r"^net:refresh$")
    )

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, search.handle_text)
    )
    application.add_handler(MessageHandler(filters.PHOTO, media.handle_photo))
    application.add_handler(
        MessageHandler(filters.Document.ALL, media.handle_document)
    )

    application.add_error_handler(_error_handler)

    logger.info("Запуск бота. Сервис: %s", settings.service_name)
    try:
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except KeyboardInterrupt:
        logger.info("Остановка по Ctrl+C")
    logger.info("Бот остановлен")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
