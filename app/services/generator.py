"""Детерминированная генерация отчётов по базовым типам запроса.

Все поля выводятся из одной персоны (`persona.Persona`), поэтому имя, ники,
email, телефон, адрес и связанные аккаунты согласованы между собой, а маски
являются производными от тех же полных значений.
"""
from __future__ import annotations

import html
from dataclasses import dataclass

from app.services import fakedata as fd
from app.services.detector import Detection, QueryType
from app.services.fakedata import Seeded, checksum_for, seed_for, sources_breakdown
from app.services.persona import Persona, build_persona


@dataclass(frozen=True)
class Report:
    payload: dict
    seed_key: str
    checksum: str
    total_found: int
    confidence: int
    risk: int


def _meta(seeded: Seeded, total: int, source_names: list[str]) -> dict:
    rng = seeded.rng
    unique = min(total, max(1, total - rng.randint(0, max(1, total // 3))))
    intersections = rng.randint(0, max(1, unique // 2))
    return {
        "confidence": rng.randint(78, 99),
        "risk": rng.randint(35, 95),
        "sources": sources_breakdown(rng, total, source_names),
        "aggregates": {
            "found": total,
            "unique": unique,
            "intersections": intersections,
            "risk_sum": (rng.randint(35, 95) * total) // 3,
        },
    }


def assemble(
    payload: dict,
    seed_key: str,
    seeded: Seeded,
    source_names: list[str],
    total: int,
) -> Report:
    meta = _meta(seeded, total, source_names)
    payload.update(meta)
    payload.setdefault("kind", "custom")
    return Report(
        payload=payload,
        seed_key=seed_key,
        checksum=checksum_for(seed_key),
        total_found=int(payload["total"]),
        confidence=int(payload["confidence"]),
        risk=int(payload["risk"]),
    )


def _build_phone(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(8, 64)
    messengers = ", ".join(rng.sample(fd.MESSENGERS, rng.randint(2, 3)))
    return {
        "header": f"📱 Телефон: <code>{p.mask_phone()}</code>",
        "open": [
            f"📡 Оператор: <b>{rng.choice(fd.OPERATORS)}</b>",
            f"🌍 Регион: <b>{p.region}</b>",
            f"🎂 Примерный возраст: <b>{p.age}</b>",
            f"💬 Мессенджеры: {messengers}",
            f"🕓 Активность: <b>{p.activity}</b>",
        ],
        "locked": [
            {"label": "Паспорт", "masked": p.mask_passport(), "full": p.passport},
            {"label": "СНИЛС", "masked": p.mask_snils(), "full": p.snils},
            {"label": "Адрес", "masked": p.mask_address(), "full": p.address},
            {"label": "Карта", "masked": p.mask_card(), "full": p.card},
        ],
        "total": total,
        "source_names": ["Операторы", "Мессенджеры", "Утечки", "Гос. реестры"],
        "similar": [f"✉️ {p.mask_email()}", f"👤 @{p.primary_handle()}"],
    }


def _build_email(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(4, 15)
    leaks = ", ".join(
        f"{name} ({rng.randint(2014, 2024)})" for name in rng.sample(fd.LEAK_SERVICES, 3)
    )
    return {
        "header": f"✉️ Email: <code>{html.escape(p.email)}</code>",
        "open": [
            f"🧨 Найден в утечках: <b>{total}</b>",
            f"📋 Источники: {leaks}",
            f"🛡 Уровень риска: <b>{rng.choice(['низкий', 'средний', 'высокий'])}</b>",
            f"🔗 Связанных аккаунтов: <b>{len(p.accounts)}</b>",
            f"🕓 Активность: <b>{p.activity}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": p.mask_phone(), "full": p.phone},
            {"label": "Паспорт", "masked": p.mask_passport(), "full": p.passport},
            {"label": "Адрес", "masked": p.mask_address(), "full": p.address},
        ],
        "total": total,
        "source_names": ["Утечки", "Почтовые сервисы", "Соцсети", "Архивы"],
        "similar": [f"👤 @{p.primary_handle()}", f"📱 {p.mask_phone()}"],
    }


def _build_username(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(5, 34)
    return {
        "header": f"👤 Ник: <code>@{html.escape(p.username)}</code>",
        "open": [
            f"🌐 Найден на платформах: <b>{total}</b>",
            f"📱 Платформы: {', '.join(p.platforms)}",
            f"🎂 Примерный возраст: <b>{p.age}</b>",
            f"🔗 Связанных аккаунтов: <b>{len(p.accounts)}</b>",
            f"🕓 Активность: <b>{p.activity}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": p.mask_phone(), "full": p.phone},
            {"label": "Email", "masked": p.mask_email(), "full": p.email},
            {"label": "Адрес", "masked": p.mask_address(), "full": p.address},
        ],
        "total": total,
        "source_names": ["Соцсети", "Форумы", "Утечки", "Индексы"],
        "similar": [f"✉️ {p.mask_email()}", f"📱 {p.mask_phone()}"],
    }


def _build_name(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(3, 19)
    return {
        "header": f"🧾 ФИО: <code>{html.escape(p.full_name)}</code>",
        "open": [
            f"🌍 Возможный регион: <b>{p.region}</b>",
            f"🎂 Примерный возраст: <b>{p.age}</b>",
            f"📇 Совпадений в базе: <b>{total}</b>",
            f"🕓 Активность: <b>{p.activity}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": p.mask_phone(), "full": p.phone},
            {"label": "Паспорт", "masked": p.mask_passport(), "full": p.passport},
            {"label": "Адрес", "masked": p.mask_address(), "full": p.address},
        ],
        "total": max(total, 3),
        "source_names": ["Гос. реестры", "Соцсети", "Утечки", "Телефония"],
        "similar": [f"👤 @{p.primary_handle()}", f"✉️ {p.mask_email()}"],
    }


def _build_plate(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(3, 41)
    return {
        "header": f"🚗 Госномер: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"🏷 Марка/модель: <b>{rng.choice(fd.CAR_BRANDS)}</b>",
            f"🎨 Цвет: <b>{rng.choice(fd.COLORS)}</b>",
            f"📅 Год выпуска: <b>{rng.randint(2005, 2024)}</b>",
            f"🌍 Регион регистрации: <b>{p.region}</b>",
            f"📚 Записей в истории: <b>{total}</b>",
        ],
        "locked": [
            {"label": "Владелец", "masked": p.mask_name(), "full": p.full_name},
            {"label": "Адрес", "masked": p.mask_address(), "full": p.address},
            {"label": "VIN", "masked": p.mask_vin(), "full": p.vin},
        ],
        "total": total,
        "source_names": ["ГИБДД", "Страховщики", "Сервисы", "Утечки"],
        "similar": [f"📱 {p.mask_phone()}", f"✉️ {p.mask_email()}"],
    }


def _build_ipv4(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(4, 12)
    return {
        "header": f"🌐 IP-адрес: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"📡 Провайдер: <b>{rng.choice(fd.PROVIDERS)}</b>",
            f"🌍 Регион: <b>{p.region}</b>",
            f"🏙 Город: <b>{p.city}</b>",
            f"🔢 ASN: <b>AS{rng.randint(1000, 65000)}</b>",
            f"🔌 Тип подключения: <b>{rng.choice(['GPON', 'Ethernet', 'LTE', 'ADSL'])}</b>",
            f"🕓 Активность: <b>{p.activity}</b>",
        ],
        "locked": [
            {"label": "Точный адрес", "masked": p.mask_address(), "full": p.address},
            {"label": "Устройств в сети", "masked": "**", "full": str(rng.randint(1, 9))},
            {"label": "GPS", "masked": p.mask_gps(), "full": p.gps},
        ],
        "total": total,
        "source_names": ["RIR", "DNS", "Сканеры", "Утечки"],
        "similar": [f"📱 {p.mask_phone()}", f"✉️ {p.mask_email()}"],
    }


def _build_url(det: Detection, p: Persona, rng) -> dict:
    total = rng.randint(6, 40)
    domain = html.escape(det.normalized)
    return {
        "header": f"🔗 Ссылка: <code>{domain}</code>",
        "open": [
            f"🏢 Регистратор: <b>{rng.choice(['REG.RU', 'RU-CENTER', 'GoDaddy', 'Namecheap'])}</b>",
            f"📅 Создан: <b>{rng.randint(2008, 2023)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}</b>",
            f"⏳ Истекает: <b>{rng.randint(2026, 2029)}-{rng.randint(1, 12):02d}</b>",
            f"🛡 Приватность WHOIS: <b>{rng.choice(['включена', 'частично', 'выключена'])}</b>",
            f"🖥 Хостинг: <b>AS{rng.randint(1000, 65000)}</b> · {p.region}",
            f"🔒 SSL: <b>{rng.choice(['Let’s Encrypt', 'DigiCert', 'GlobalSign'])}</b> до {rng.randint(2026, 2028)}",
            f"🧩 Стек: {rng.choice(['Nginx + PHP', 'Apache + WordPress', 'Node.js', 'Cloudflare + React'])}",
            f"💬 Упоминаний в сети: <b>{rng.randint(3, 220)}</b>",
        ],
        "locked": [
            {"label": "Контакты админа", "masked": p.mask_email(), "full": p.email},
            {"label": "Владелец домена", "masked": p.mask_name(), "full": p.full_name},
            {
                "label": "Панель сервера",
                "masked": "https://***/admin",
                "full": f"https://{det.normalized}/admin",
            },
        ],
        "total": total,
        "source_names": ["WHOIS", "DNS", "SSL", "Архивы", "Упоминания"],
        "similar": [f"📱 {p.mask_phone()}", f"✉️ {p.mask_email()}"],
    }


_BUILDERS = {
    QueryType.PHONE: _build_phone,
    QueryType.EMAIL: _build_email,
    QueryType.USERNAME: _build_username,
    QueryType.NAME: _build_name,
    QueryType.PLATE: _build_plate,
    QueryType.IPV4: _build_ipv4,
    QueryType.URL: _build_url,
}


def _persona_for(detection: Detection, seed_key: str) -> Persona:
    persona_seed = seed_for(seed_key + "|persona")
    if detection.kind is QueryType.PHONE:
        return build_persona(persona_seed, phone=detection.normalized)
    if detection.kind is QueryType.EMAIL:
        return build_persona(persona_seed, email=detection.normalized)
    if detection.kind is QueryType.USERNAME:
        return build_persona(persona_seed, username=detection.normalized)
    if detection.kind is QueryType.NAME:
        return build_persona(persona_seed, name=detection.raw.strip())
    return build_persona(persona_seed)


def build_report(detection: Detection) -> Report:
    """Строит детерминированный payload для распознанного запроса."""
    if detection.kind not in _BUILDERS or not detection.normalized:
        raise ValueError("Невозможно сформировать отчёт для нераспознанного запроса")

    seed_key = f"{detection.kind.value}:{detection.normalized}"
    seeded = Seeded(seed_for(seed_key))
    persona = _persona_for(detection, seed_key)

    payload = _BUILDERS[detection.kind](detection, persona, seeded.rng)
    payload["kind"] = detection.kind.value
    payload["identity"] = persona.identity()
    source_names = payload.pop("source_names")
    return assemble(payload, seed_key, seeded, source_names, int(payload["total"]))
