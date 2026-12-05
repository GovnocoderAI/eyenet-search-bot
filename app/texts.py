"""Все тексты и шаблоны интерфейса. HTML parse_mode."""
from __future__ import annotations

import html

SEP = "━━━━━━━━━━━━━━━━━━"

KIND_EMOJI = {
    "phone": "📱",
    "email": "✉️",
    "username": "👤",
    "name": "🧾",
    "plate": "🚗",
    "ipv4": "🌐",
    "url": "🔗",
    "deanon": "🧬",
    "link": "🔗",
    "photo": "🖼",
    "file": "📄",
}


def start_text(service_name: str, updated_date: str) -> str:
    name = html.escape(service_name)
    return (
        f"<b>{name}</b>\n"
        f"{SEP}\n"
        "Добро пожаловать в поисковую систему нового поколения.\n"
        f"{SEP}\n"
        f"🛰 База обновлена: <b>{updated_date}</b>\n"
        "🌐 Источников: <b>47</b> · узлов: <b>128</b>\n"
        "🗄 Записей: <b>2.1 млрд</b>\n"
        "⚡ Среднее время отчёта: <b>7.4 сек</b>\n"
        f"{SEP}\n"
        "Выберите раздел:"
    )


HELP_TEXT = (
    "📖 <b>Помощь</b>\n"
    f"{SEP}\n"
    "<b>🔍 Поиск</b> — телефон, email, ник, ФИО, госномер, IPv4, ссылка.\n"
    "<b>🧰 Инструменты:</b>\n"
    "• 🧬 Деанонимизация — связки аккаунтов и личности\n"
    "• 🔗 По ссылке — WHOIS, хостинг, SSL\n"
    "• 🖼 Фото — обратный поиск по изображению\n"
    "• 📄 Файл — анализ .txt/.csv/.log на совпадения\n"
    "<b>📂 Мои отчёты</b> — история запросов.\n"
    "<b>💎 Магазин</b> — кредиты и Premium.\n"
    "<b>💰 Кошелёк</b> — баланс и счета.\n"
    "<b>🎁 Рефералы</b> — приглашения.\n"
    "<b>📡 Статус сети</b> — состояние узлов.\n"
    f"{SEP}\n"
    "1 кредит открывает одно скрытое поле отчёта. Premium снимает лимит и открывает всё."
)

SEARCH_PROMPT = (
    "🔍 <b>Введите запрос</b>\n"
    f"{SEP}\n"
    "Телефон, email, ник, ФИО, госномер, IPv4 или ссылка.\n\n"
    "Примеры:\n"
    "• <code>+7 999 123-45-67</code>\n"
    "• <code>name@mail.ru</code>\n"
    "• <code>@username</code>\n"
    "• <code>Иванов Иван Иванович</code>\n"
    "• <code>А123ВС77</code>\n"
    "• <code>95.24.10.7</code>\n"
    "• <code>https://example.com</code>"
)

SEARCH_INVALID = (
    "⚠️ <b>Запрос не распознан</b>\n"
    f"{SEP}\n"
    "Допустимые форматы:\n"
    "• 📱 <code>+7 999 123-45-67</code>\n"
    "• ✉️ <code>name@mail.ru</code>\n"
    "• 👤 <code>@username</code>\n"
    "• 🧾 <code>Иванов Иван Иванович</code>\n"
    "• 🚗 <code>А123ВС77</code>\n"
    "• 🌐 <code>95.24.10.7</code>\n"
    "• 🔗 <code>https://example.com</code>"
)

MENU_TOOLS = (
    "🧰 <b>Инструменты</b>\n"
    f"{SEP}\n"
    "Выберите модуль:"
)

DEANON_PROMPT = (
    "🧬 <b>Деанонимизация</b>\n"
    f"{SEP}\n"
    "Отправьте идентификатор: телефон, email, ник, ФИО, ссылку — любую строку.\n"
    "Система построит связку аккаунтов и личности."
)

LINK_PROMPT = (
    "🔗 <b>Анализ ссылки</b>\n"
    f"{SEP}\n"
    "Отправьте URL или домен, например:\n"
    "<code>https://example.com</code> или <code>example.com</code>"
)

LINK_INVALID = (
    "⚠️ <b>Некорректная ссылка</b>\n"
    f"{SEP}\n"
    "Пришлите URL или домен: <code>example.com</code>"
)

PHOTO_PROMPT = (
    "🖼 <b>Фото-движок</b>\n"
    f"{SEP}\n"
    "Отправьте фото. Система выполнит обратный поиск по изображению."
)

FILE_PROMPT = (
    "📄 <b>Анализ файла</b>\n"
    f"{SEP}\n"
    "Отправьте текстовый файл (<code>.txt</code>, <code>.csv</code>, <code>.log</code>) "
    "— система найдёт в нём совпадения с базами."
)

FILE_INVALID = (
    "⚠️ <b>Файл не принят</b>\n"
    f"{SEP}\n"
    "Поддерживаются только текстовые файлы до 1 МБ."
)

PHOTO_INVALID = (
    "⚠️ Фото не распознано. Отправьте изображение ещё раз."
)


def limit_text(used: int, free: int, reset: str) -> str:
    return (
        "⛔ <b>Дневной лимит исчерпан</b>\n"
        f"{SEP}\n"
        f"Использовано: <b>{used} из {free}</b>\n"
        f"🕒 Сброс через: <b>{reset}</b>\n"
        f"{SEP}\n"
        "Оформите Premium или кредиты для продолжения."
    )


def profile_text(profile: dict, free: int, referral: str) -> str:
    premium = profile["premium"]
    if premium:
        until = "навсегда" if str(profile["premium_until"]).startswith("9999") else str(profile["premium_until"])[:10]
        plan = f"<b>Premium</b> (до {until})"
    else:
        plan = "<b>Free</b>"
    return (
        "👤 <b>Профиль</b>\n"
        f"{SEP}\n"
        f"🆔 ID: <code>{profile['user_id']}</code>\n"
        f"📅 Регистрация: <b>{profile['first_seen'][:10]}</b>\n"
        f"💳 Тариф: {plan}\n"
        f"💠 Кредиты: <b>{profile['credits']}</b>\n"
        f"📊 Запросов сегодня: <b>{profile['requests_today']}/{free}</b>\n"
        f"👥 Приглашено: <b>{profile['referred_count']}</b>\n"
        f"{SEP}\n"
        "🔗 Реферальная ссылка:\n"
        f"<code>{html.escape(referral)}</code>"
    )


SHOP_TEXT = (
    "💎 <b>Магазин</b>\n"
    f"{SEP}\n"
    "Кредиты открывают скрытые поля отчётов. Premium снимает лимит и открывает всё.\n"
    f"{SEP}\n"
    "Выберите товар:"
)


def product_text(product_id: str, title: str, rub: int, stars: int) -> str:
    return (
        "🛒 <b>Оформление покупки</b>\n"
        f"{SEP}\n"
        f"📦 Товар: <b>{html.escape(title)}</b>\n"
        f"💵 Цена: <b>{rub} ₽</b> · ⭐ <b>{stars}</b>\n"
        f"{SEP}\n"
        "Выберите способ оплаты:"
    )


def invoice_text(seq: int, invoice: dict) -> str:
    lines = [
        f"🧾 <b>Счёт #INV-{seq:06d}</b>",
        SEP,
        f"📦 Товар: <b>{html.escape(invoice['item_title'])}</b>",
        f"💳 Метод: <b>{html.escape(invoice['method'])}</b> · {html.escape(invoice['network'])}",
    ]
    if invoice["method"] == "stars":
        lines.append(f"⭐ К оплате: <b>{invoice['amount']} Stars</b> (~{invoice['rub']} ₽)")
    else:
        lines.append(
            f"🪙 К оплате: <b>{invoice['amount']} {invoice['coin_name']}</b> (~{invoice['rub']} ₽)"
        )
        if invoice.get("address"):
            lines.append(f"📬 Адрес: <code>{invoice['address']}</code>")
        if invoice.get("memo"):
            lines.append(f"🏷 Memo/Tag: <code>{invoice['memo']}</code>")
        lines.append(f"⛽ Комиссия сети: ~{invoice['fee']} {invoice['coin_name']}")
    lines.append("⏳ Счёт действует 15 минут")
    lines.append(SEP)
    lines.append("После оплаты нажмите «Проверить оплату».")
    return "\n".join(lines)


PAYMENT_PENDING = (
    "⏳ <b>Ожидание подтверждения</b>\n"
    f"{SEP}\n"
    "Транзакция ещё не найдена в сети. Чем дольше счёт активен, тем выше шанс "
    "подтверждения — обычно 1–3 минуты.\n"
    "Нажмите «Проверить оплату» ещё раз."
)

PAYMENT_FAILED = (
    "❌ <b>Платёж отклонён</b>\n"
    f"{SEP}\n"
    "Шлюз отклонил операцию. Попробуйте другой способ оплаты."
)


def payment_success_text(item_title: str, reward_line: str) -> str:
    return (
        "✅ <b>Оплата подтверждена</b>\n"
        f"{SEP}\n"
        f"📦 Товар: <b>{html.escape(item_title)}</b>\n"
        f"{reward_line}\n"
        f"{SEP}\n"
        "Спасибо за покупку!"
    )


INSUFFICIENT_CREDITS = (
    "💠 <b>Недостаточно кредитов</b>\n"
    f"{SEP}\n"
    "Для открытия скрытых полей нужны кредиты. Пополните баланс в магазине."
)

NO_REPORTS = (
    "📂 <b>Мои отчёты</b>\n"
    f"{SEP}\n"
    "Пока пусто. Сделайте первый запрос в разделе «Поиск»."
)


def history_text(items: list[dict]) -> str:
    lines = ["📂 <b>Мои отчёты</b>", SEP]
    for item in items:
        emoji = KIND_EMOJI.get(item["kind"], "🔎")
        revealed = "🔓" if item["revealed"] else "🔒"
        lines.append(
            f"{emoji} <code>{item['report_id']}</code> · {item['total']} записей · "
            f"{item['confidence']}% {revealed}"
        )
        lines.append(f"    {html.escape(item['preview'])}")
    lines.append(SEP)
    lines.append("Нажмите на отчёт, чтобы открыть его.")
    return "\n".join(lines)


def wallet_text(profile: dict, invoices: list[dict]) -> str:
    lines = [
        "💰 <b>Кошелёк</b>",
        SEP,
        f"💠 Кредиты: <b>{profile['credits']}</b>",
        f"💎 Premium: <b>{'активен' if profile['premium'] else 'нет'}</b>",
    ]
    if invoices:
        lines.append(SEP)
        lines.append("<b>Последние счета:</b>")
        status_emoji = {"success": "✅", "failed": "❌", "pending": "⏳"}
        for inv in invoices:
            emoji = status_emoji.get(inv["status"], "•")
            lines.append(
                f"{emoji} #INV-{inv['seq']:06d} · {html.escape(inv['item_title'])} · "
                f"{inv['method']}"
            )
    else:
        lines.append(SEP)
        lines.append("Счетов пока нет.")
    return "\n".join(lines)


def invoice_detail_text(seq: int, invoice: dict) -> str:
    status = {"success": "✅ оплачен", "failed": "❌ отклонён", "pending": "⏳ ожидает"}.get(
        invoice["status"], invoice["status"]
    )
    lines = [
        f"🧾 <b>Счёт #INV-{seq:06d}</b>",
        SEP,
        f"📦 {html.escape(invoice['item_title'])}",
        f"💳 {html.escape(invoice['method'])}",
        f"Статус: <b>{status}</b>",
    ]
    if invoice.get("address"):
        lines.append(f"📬 <code>{invoice['address']}</code>")
    return "\n".join(lines)


def referrals_text(link: str, invited: int) -> str:
    return (
        "🎁 <b>Рефералы</b>\n"
        f"{SEP}\n"
        f"👥 Приглашено: <b>{invited}</b>\n"
        "За каждого приглашённого начисляется бонус (симуляция).\n"
        f"{SEP}\n"
        "🔗 Ваша ссылка:\n"
        f"<code>{html.escape(link)}</code>\n\n"
        "Отправьте её друзьям — они откроют бота по ссылке."
    )


def network_text(nodes: int, total_nodes: int, latency: int, queue: int, version: str) -> str:
    return (
        "📡 <b>Статус сети</b>\n"
        f"{SEP}\n"
        f"🟢 Узлы: <b>{nodes}/{total_nodes}</b>\n"
        f"⚡ Задержка: <b>{latency} мс</b>\n"
        f"📥 Очередь: <b>{queue}</b> запросов\n"
        f"🗄 Версия БД: <b>{version}</b>\n"
        f"🛰 Последняя синхронизация: <b>только что</b>\n"
        f"{SEP}\n"
        "Все системы работают в штатном режиме."
    )


def stats_text(stats: dict) -> str:
    return (
        "📊 <b>Статистика</b>\n"
        f"{SEP}\n"
        f"👥 Пользователей: <b>{stats['users']}</b>\n"
        f"🔍 Запросов: <b>{stats['total_requests']}</b>\n"
        f"📂 Отчётов: <b>{stats['reports']}</b>\n"
        f"🧾 Счетов: <b>{stats['invoices']}</b>\n"
        f"✅ Успешных оплат: <b>{stats['payments_success']}</b>\n"
        f"💎 Активных Premium: <b>{stats['active_premium']}</b>\n"
        f"👆 Нажатий «Оплатить»: <b>{stats['premium_clicks']}</b>"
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
