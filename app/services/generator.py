"""Детерминированная генерация отчётов через Faker (ru_RU).

seed = sha256(тип + нормализованный запрос) -> одинаковый запрос всегда даёт
одинаковый отчёт, независимо от перезапусков процесса.
"""
from __future__ import annotations

import hashlib
import html
import random
import re
from dataclasses import dataclass

from faker import Faker

from app.services.detector import Detection, QueryType

SEP = "━━━━━━━━━━━━━━━━━━"

_local = Faker("ru_RU")

_OPERATORS = ["МТС", "Билайн", "МегаФон", "Tele2", "Yota", "Тинькофф Мобайл"]
_REGIONS = [
    "Москва",
    "Московская область",
    "Санкт-Петербург",
    "Ленинградская область",
    "Свердловская область",
    "Новосибирская область",
    "Татарстан",
    "Краснодарский край",
    "Ростовская область",
    "Нижегородская область",
]
_MESSENGERS = ["Telegram", "WhatsApp", "Viber", "Signal"]
_PROVIDERS = ["Ростелеком", "МТС", "Билайн", "МегаФон", "Дом.ру", "ТТК"]
_LEAK_SERVICES = [
    "RuMarket",
    "CloudBox",
    "PayFlow",
    "ShopLine",
    "MailPilot",
    "StreamHub",
    "TravelGo",
    "MedPro",
    "BankNet",
    "FitApp",
]
_PLATFORMS = ["Telegram", "VK", "OK", "TikTok", "GitHub", "Steam", "Pinterest", "Discord"]
_CAR_BRANDS = [
    "Lada Vesta",
    "Kia Rio",
    "Hyundai Solaris",
    "Toyota Camry",
    "Skoda Octavia",
    "Volkswagen Polo",
    "Renault Logan",
    "BMW 3 series",
    "Mercedes C-class",
    "Nissan Qashqai",
]
_COLORS = ["чёрный", "белый", "серебристый", "серый", "синий", "красный", "коричневый"]


@dataclass(frozen=True)
class Report:
    report_id: str
    text: str
    total_found: int


def _seed(normalized: str) -> int:
    return int(hashlib.sha256(normalized.encode("utf-8")).hexdigest(), 16)


def _report_id(normalized: str) -> str:
    digest = hashlib.sha256(("rpt:" + normalized).encode("utf-8")).hexdigest()
    return "#RPT-" + digest[:6].upper()


def _activity(rng: random.Random) -> str:
    choice = rng.randint(0, 3)
    if choice == 0:
        return "сегодня"
    if choice == 1:
        return f"{rng.randint(1, 6)} дн. назад"
    if choice == 2:
        return f"{rng.randint(1, 5)} нед. назад"
    return f"{rng.randint(1, 11)} мес. назад"


def _mask_phone(normalized: str) -> str:
    digits = re.sub(r"\D", "", normalized)
    head = digits[1] if len(digits) > 1 else "9"
    tail = digits[-2:] if len(digits) >= 2 else "00"
    return f"+7 {head}** ***-**-{tail}"


def _mask_random_phone(rng: random.Random) -> str:
    return f"+7 {rng.randint(1, 9)}** ***-**-{rng.randint(10, 99):02d}"


def _mask_passport(rng: random.Random) -> str:
    return f"{rng.randint(10, 99)}** ******"


def _mask_card(rng: random.Random) -> str:
    return f"**** **** **** {rng.randint(10, 99):02d}"


def _mask_snils() -> str:
    return "***-***-*** **"


def _mask_address(rng: random.Random) -> str:
    letter = rng.choice("АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ")
    return f"ул. {letter}*****, д. **"


def _mask_email(rng: random.Random) -> str:
    domain = rng.choice(["mail.ru", "yandex.ru", "gmail.com", "bk.ru"])
    return f"{rng.choice('abcdefghijklmnopqrstuvwxyz')}*****@{domain}"


def _mask_name(fake: Faker) -> str:
    parts = fake.name().split()
    if len(parts) >= 3:
        last, first, middle = parts[0], parts[1], parts[2]
        return f"{last[0]}*** {first[0]}.{middle[0]}."
    if len(parts) == 2:
        last, first = parts
        return f"{last[0]}*** {first[0]}."
    return "***"


def _build_phone(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(8, 64)
    messengers = ", ".join(rng.sample(_MESSENGERS, rng.randint(2, 3)))
    return {
        "header": f"📱 Телефон: <code>{_mask_phone(det.normalized)}</code>",
        "open": [
            f"📡 Оператор: <b>{rng.choice(_OPERATORS)}</b>",
            f"🌍 Регион: <b>{rng.choice(_REGIONS)}</b>",
            f"🎂 Примерный возраст: <b>{rng.randint(18, 65)}</b>",
            f"💬 Мессенджеры: {messengers}",
            f"🕓 Активность: <b>{_activity(rng)}</b>",
        ],
        "closed": [
            f"🔒 Паспорт: {_mask_passport(rng)}",
            f"🔒 СНИЛС: {_mask_snils()}",
            f"🔒 Адрес: {_mask_address(rng)}",
            f"🔒 Банковская карта: {_mask_card(rng)}",
        ],
        "total": total,
    }


def _build_email(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(4, 15)
    services = rng.sample(_LEAK_SERVICES, 3)
    leaks = ", ".join(f"{name} ({rng.randint(2014, 2024)})" for name in services)
    return {
        "header": f"✉️ Email: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"🧨 Найден в утечках: <b>{total}</b>",
            f"📋 Источники: {leaks}",
            f"🛡 Уровень риска: <b>{rng.choice(['низкий', 'средний', 'высокий'])}</b>",
            f"🔗 Связанных аккаунтов: <b>{rng.randint(1, 9)}</b>",
            f"🕓 Активность: <b>{_activity(rng)}</b>",
        ],
        "closed": [
            f"🔒 Телефон: {_mask_random_phone(rng)}",
            f"🔒 Паспорт: {_mask_passport(rng)}",
            f"🔒 Адрес: {_mask_address(rng)}",
        ],
        "total": total,
    }


def _build_username(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(5, 34)
    platforms = ", ".join(rng.sample(_PLATFORMS, rng.randint(2, 4)))
    return {
        "header": f"👤 Ник: <code>@{html.escape(det.normalized)}</code>",
        "open": [
            f"🌐 Найден на платформах: <b>{total}</b>",
            f"📱 Платформы: {platforms}",
            f"🎂 Примерный возраст: <b>{rng.randint(16, 45)}</b>",
            f"🕓 Активность: <b>{_activity(rng)}</b>",
        ],
        "closed": [
            f"🔒 Телефон: {_mask_random_phone(rng)}",
            f"🔒 Email: {_mask_email(rng)}",
            f"🔒 Адрес: {_mask_address(rng)}",
        ],
        "total": total,
    }


def _build_name(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(3, 19)
    return {
        "header": f"🧾 ФИО: <code>{html.escape(det.raw.strip())}</code>",
        "open": [
            f"🌍 Возможный регион: <b>{rng.choice(_REGIONS)}</b>",
            f"🎂 Примерный возраст: <b>{rng.randint(20, 70)}</b>",
            f"📇 Совпадений в базе: <b>{total}</b>",
            f"🕓 Активность: <b>{_activity(rng)}</b>",
        ],
        "closed": [
            f"🔒 Телефон: {_mask_random_phone(rng)}",
            f"🔒 Паспорт: {_mask_passport(rng)}",
            f"🔒 Адрес: {_mask_address(rng)}",
        ],
        "total": max(total, 3),
    }


def _build_plate(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(3, 41)
    return {
        "header": f"🚗 Госномер: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"🏷 Марка/модель: <b>{rng.choice(_CAR_BRANDS)}</b>",
            f"🎨 Цвет: <b>{rng.choice(_COLORS)}</b>",
            f"📅 Год выпуска: <b>{rng.randint(2005, 2024)}</b>",
            f"🌍 Регион регистрации: <b>{rng.choice(_REGIONS)}</b>",
            f"📚 Записей в истории: <b>{total}</b>",
        ],
        "closed": [
            f"🔒 Владелец: {_mask_name(fake)}",
            f"🔒 Адрес: {_mask_address(rng)}",
            f"🔒 VIN: {'*' * 14}{rng.randint(10, 99)}",
        ],
        "total": total,
    }


def _build_ipv4(det: Detection, fake: Faker, rng: random.Random) -> dict:
    total = rng.randint(4, 12)
    return {
        "header": f"🌐 IP-адрес: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"📡 Провайдер: <b>{rng.choice(_PROVIDERS)}</b>",
            f"🌍 Регион: <b>{rng.choice(_REGIONS)}</b>",
            f"🏙 Город: <b>{fake.city()}</b>",
            f"🔢 ASN: <b>AS{rng.randint(1000, 65000)}</b>",
            f"🔌 Тип подключения: <b>{rng.choice(['GPON', 'Ethernet', 'LTE', 'ADSL'])}</b>",
            f"🕓 Активность: <b>{_activity(rng)}</b>",
        ],
        "closed": [
            f"🔒 Точный адрес: {_mask_address(rng)}",
            f"🔒 Устройств в сети: {rng.randint(1, 5)}",
        ],
        "total": total,
    }


_BUILDERS = {
    QueryType.PHONE: _build_phone,
    QueryType.EMAIL: _build_email,
    QueryType.USERNAME: _build_username,
    QueryType.NAME: _build_name,
    QueryType.PLATE: _build_plate,
    QueryType.IPV4: _build_ipv4,
}


def _render(report_id: str, payload: dict) -> str:
    total = int(payload["total"])
    lines = [
        f"<b>🛰 ОТЧЁТ {report_id}</b>",
        SEP,
        payload["header"],
        "",
    ]
    lines.extend(payload["open"])
    if payload["closed"]:
        lines.append("")
        lines.append("<b>🔒 Закрытые данные</b>")
        for item in payload["closed"]:
            lines.append(f"{item} — <i>Доступно в Premium</i>")
    lines.append(SEP)
    lines.append(f"📊 Найдено записей: <b>{total}</b> · Показано 3 из {total}")
    lines.append("🔓 <b>Полный отчёт — в Premium</b>")
    return "\n".join(lines)


def generate_report(detection: Detection) -> Report:
    """Строит детерминированный HTML-отчёт для распознанного запроса."""
    if detection.kind is QueryType.UNKNOWN or not detection.normalized:
        raise ValueError("Невозможно сформировать отчёт для нераспознанного запроса")

    builder = _BUILDERS[detection.kind]
    seed = _seed(f"{detection.kind.value}:{detection.normalized}")
    _local.seed_instance(seed)
    rng = random.Random(seed)

    payload = builder(detection, _local, rng)
    report_id = _report_id(detection.normalized)
    return Report(
        report_id=report_id,
        text=_render(report_id, payload),
        total_found=int(payload["total"]),
    )
