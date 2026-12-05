"""Все тексты и шаблоны интерфейса. HTML parse_mode."""
from __future__ import annotations

import html

SEP = "━━━━━━━━━━━━━━━━━━"


def start_text(service_name: str, updated_date: str) -> str:
    name = html.escape(service_name)
    return (
        f"<b>{name}</b>\n"
        f"{SEP}\n"
        "Добро пожаловать в поисковую систему нового поколения.\n"
        f"{SEP}\n"
        f"🛰 База обновлена: <b>{updated_date}</b>\n"
        "🌐 Источников: <b>47</b>\n"
        "🗄 Записей: <b>2.1 млрд</b>\n"
        "⚡ Среднее время отчёта: <b>7.4 сек</b>\n"
        f"{SEP}\n"
        "Выберите действие:"
    )


HELP_TEXT = (
    "📖 <b>Помощь</b>\n"
    f"{SEP}\n"
    "Введите запрос в строку сообщения — система распознает тип данных "
    "и сформирует отчёт.\n\n"
    "<b>Поддерживаемые форматы:</b>\n"
    "• 📱 телефон — <code>+7 999 123-45-67</code>\n"
    "• ✉️ email — <code>name@mail.ru</code>\n"
    "• 👤 ник — <code>@username</code>\n"
    "• 🧾 ФИО — <code>Иванов Иван Иванович</code>\n"
    "• 🚗 госномер — <code>А123ВС77</code>\n"
    "• 🌐 IPv4 — <code>95.24.10.7</code>\n"
    f"{SEP}\n"
    "Бесплатный тариф ограничен по числу запросов в сутки. "
    "Закрытые поля доступны в Premium."
)

SEARCH_PROMPT = (
    "🔍 <b>Введите запрос</b>\n"
    f"{SEP}\n"
    "Отправьте телефон, email, ник, ФИО, госномер или IPv4 одним сообщением.\n\n"
    "Примеры:\n"
    "• <code>+7 999 123-45-67</code>\n"
    "• <code>name@mail.ru</code>\n"
    "• <code>@username</code>\n"
    "• <code>Иванов Иван Иванович</code>\n"
    "• <code>А123ВС77</code>\n"
    "• <code>95.24.10.7</code>"
)

SEARCH_INVALID = (
    "⚠️ <b>Запрос не распознан</b>\n"
    f"{SEP}\n"
    "Не удалось определить тип данных. Допустимые форматы:\n\n"
    "• 📱 телефон — <code>+7 999 123-45-67</code>\n"
    "• ✉️ email — <code>name@mail.ru</code>\n"
    "• 👤 ник — <code>@username</code>\n"
    "• 🧾 ФИО — <code>Иванов Иван Иванович</code>\n"
    "• 🚗 госномер — <code>А123ВС77</code>\n"
    "• 🌐 IPv4 — <code>95.24.10.7</code>"
)


def limit_text(used: int, free: int, reset: str) -> str:
    return (
        "⛔ <b>Дневной лимит исчерпан</b>\n"
        f"{SEP}\n"
        f"Использовано запросов: <b>{used} из {free}</b>\n"
        f"🕒 Сброс через: <b>{reset}</b>\n"
        f"{SEP}\n"
        "Оформите Premium для неограниченного доступа и открытия закрытых полей."
    )


def profile_text(
    user_id: int,
    first_seen: str,
    used: int,
    free: int,
    referral: str,
) -> str:
    return (
        "👤 <b>Профиль</b>\n"
        f"{SEP}\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"📅 Регистрация: <b>{first_seen}</b>\n"
        "💳 Тариф: <b>Free</b>\n"
        f"📊 Запросов сегодня: <b>{used}/{free}</b>\n"
        f"{SEP}\n"
        "🔗 Ваша реферальная ссылка:\n"
        f"<code>{html.escape(referral)}</code>"
    )


PREMIUM_TARIFFS = (
    "💎 <b>Premium</b>\n"
    f"{SEP}\n"
    "Неограниченные запросы и доступ к закрытым полям отчётов.\n"
    f"{SEP}\n"
    "Выберите тариф:"
)


def premium_invoice(plan_name: str, stage: str) -> str:
    return f"💳 Тариф: <b>{html.escape(plan_name)}</b>\n\n{stage}"


PREMIUM_FAIL = (
    "⚠️ <b>Платёжный шлюз временно недоступен</b>\n"
    f"{SEP}\n"
    "Не удалось создать счёт. Попробуйте позже или обратитесь в поддержку."
)


def stats_text(users: int, total_requests: int, premium_clicks: int) -> str:
    return (
        "📊 <b>Статистика</b>\n"
        f"{SEP}\n"
        f"👥 Пользователей: <b>{users}</b>\n"
        f"🔍 Запросов: <b>{total_requests}</b>\n"
        f"💎 Нажатий «Оплатить»: <b>{premium_clicks}</b>"
    )


NEWYEAR_TEXT = (
    "🎄 <b>С Новым годом!</b>\n"
    f"{SEP}\n"
    "Пусть новый год принесёт только полезные находки, "
    "стабильные серверы и чистые базы. ✨\n\n"
    "Спасибо, что пользуетесь сервисом!"
)

NEWYEAR_SHARE = "С Новым годом! 🎄 Пусть новый год принесёт только полезные находки."

REFERRAL_GREETING = (
    "👋 <b>Добро пожаловать по приглашению!</b>\n"
    f"{SEP}\n"
    "Вы перешли по реферальной ссылке. Приятной работы с сервисом."
)
