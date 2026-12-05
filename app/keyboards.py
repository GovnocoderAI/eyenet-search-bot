"""Инлайн-клавиатуры бота."""
from __future__ import annotations

from urllib.parse import quote

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔍 Поиск", callback_data="menu:search")],
            [InlineKeyboardButton("🧰 Инструменты", callback_data="menu:tools")],
            [
                InlineKeyboardButton("📂 Мои отчёты", callback_data="menu:history"),
                InlineKeyboardButton("💎 Магазин", callback_data="menu:shop"),
            ],
            [
                InlineKeyboardButton("💰 Кошелёк", callback_data="menu:wallet"),
                InlineKeyboardButton("👤 Профиль", callback_data="menu:profile"),
            ],
            [
                InlineKeyboardButton("🎁 Рефералы", callback_data="menu:referrals"),
                InlineKeyboardButton("📡 Статус", callback_data="menu:network"),
            ],
            [InlineKeyboardButton("📖 Помощь", callback_data="menu:help")],
        ]
    )


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("🏠 В меню", callback_data="menu:back")]]
    )


def menu_tools_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🧬 Деанонимизация", callback_data="tools:deanon")],
            [InlineKeyboardButton("🔗 По ссылке", callback_data="tools:link")],
            [InlineKeyboardButton("🖼 По фото", callback_data="tools:photo")],
            [InlineKeyboardButton("📄 Анализ файла", callback_data="tools:file")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def search_prompt_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("🏠 В меню", callback_data="menu:back")]]
    )


def after_report_kb(seq: int, locked_count: int, premium: bool) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if locked_count and not premium:
        rows.append(
            [
                InlineKeyboardButton(
                    f"🔓 Открыть скрытые ({locked_count} кред.)",
                    callback_data=f"rep:unlock:{seq}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton("🔍 Новый поиск", callback_data="menu:search"),
            InlineKeyboardButton("🧰 Инструменты", callback_data="menu:tools"),
        ]
    )
    rows.append([InlineKeyboardButton("🏠 В меню", callback_data="menu:back")])
    return InlineKeyboardMarkup(rows)


def limit_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("💎 В магазин", callback_data="menu:shop")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def shop_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("10 кредитов — 149 ₽ / 75⭐", callback_data="shop:view:c10")],
            [InlineKeyboardButton("30 кредитов — 349 ₽ / 190⭐", callback_data="shop:view:c30")],
            [InlineKeyboardButton("100 кредитов — 990 ₽ / 550⭐", callback_data="shop:view:c100")],
            [InlineKeyboardButton("Premium · 1 день — 149 ₽", callback_data="shop:view:p1")],
            [InlineKeyboardButton("Premium · 7 дней — 490 ₽", callback_data="shop:view:p7")],
            [InlineKeyboardButton("Premium · навсегда — 1990 ₽", callback_data="shop:view:pf")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def product_kb(product_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("⭐ Telegram Stars", callback_data=f"shop:pay:{product_id}:stars")],
            [
                InlineKeyboardButton("₿ BTC", callback_data=f"shop:pay:{product_id}:btc"),
                InlineKeyboardButton("Ξ ETH", callback_data=f"shop:pay:{product_id}:eth"),
            ],
            [
                InlineKeyboardButton("⟠ TRX", callback_data=f"shop:pay:{product_id}:trx"),
                InlineKeyboardButton("💎 TON", callback_data=f"shop:pay:{product_id}:ton"),
            ],
            [InlineKeyboardButton("⬅️ К товарам", callback_data="menu:shop")],
        ]
    )


def invoice_kb(seq: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔄 Проверить оплату", callback_data=f"pay:check:{seq}")],
            [
                InlineKeyboardButton("🧾 К счетам", callback_data="menu:wallet"),
                InlineKeyboardButton("🏠 В меню", callback_data="menu:back"),
            ],
        ]
    )


def payment_result_kb(seq: int, success: bool = False) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if not success:
        rows.append(
            [InlineKeyboardButton("🔄 Проверить снова", callback_data=f"pay:check:{seq}")]
        )
        rows.append([InlineKeyboardButton("💎 В магазин", callback_data="menu:shop")])
    else:
        rows.append([InlineKeyboardButton("💰 Кошелёк", callback_data="menu:wallet")])
        rows.append([InlineKeyboardButton("🔍 Поиск", callback_data="menu:search")])
    rows.append([InlineKeyboardButton("🏠 В меню", callback_data="menu:back")])
    return InlineKeyboardMarkup(rows)


def insufficient_credits_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("💎 Купить кредиты", callback_data="menu:shop")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def history_kb(items: list[dict]) -> InlineKeyboardMarkup:
    from app.texts import KIND_EMOJI

    rows: list[list[InlineKeyboardButton]] = []
    for item in items:
        emoji = KIND_EMOJI.get(item["kind"], "🔎")
        rows.append(
            [
                InlineKeyboardButton(
                    f"{emoji} {item['report_id']}",
                    callback_data=f"hist:open:{item['seq']}",
                )
            ]
        )
    rows.append([InlineKeyboardButton("🏠 В меню", callback_data="menu:back")])
    return InlineKeyboardMarkup(rows)


def wallet_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("➕ Пополнить", callback_data="menu:shop")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def referrals_kb(link: str) -> InlineKeyboardMarkup:
    share = "https://t.me/share/url?url=" + quote(link)
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("📤 Поделиться", url=share)],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def network_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔄 Обновить", callback_data="net:refresh")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def newyear_kb(share_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("📤 Переслать", url=share_url)]]
    )
