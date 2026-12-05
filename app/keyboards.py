"""Инлайн-клавиатуры бота."""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔍 Поиск", callback_data="menu:search")],
            [
                InlineKeyboardButton("👤 Профиль", callback_data="menu:profile"),
                InlineKeyboardButton("💎 Premium", callback_data="menu:premium"),
            ],
            [InlineKeyboardButton("📖 Помощь", callback_data="menu:help")],
        ]
    )


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("🏠 В меню", callback_data="menu:back")]]
    )


def search_prompt_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("🏠 В меню", callback_data="menu:back")]]
    )


def after_report_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔍 Новый поиск", callback_data="menu:search")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def limit_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("💎 Оформить Premium", callback_data="menu:premium")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def premium_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("1 день — 149 ₽", callback_data="premium:plan:1")],
            [InlineKeyboardButton("7 дней — 490 ₽", callback_data="premium:plan:7")],
            [InlineKeyboardButton("Навсегда — 1990 ₽", callback_data="premium:plan:forever")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def premium_fail_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔁 Попробовать снова", callback_data="premium:retry")],
            [InlineKeyboardButton("🏠 В меню", callback_data="menu:back")],
        ]
    )


def newyear_kb(share_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("📤 Переслать", url=share_url)]]
    )
