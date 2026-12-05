"""Детерминированная генерация отчётов по базовым типам запроса.

Возвращает payload (dict), который затем рендерится в `render.py`.
"""
from __future__ import annotations

import html
from dataclasses import dataclass

from app.services import fakedata as fd
from app.services.detector import Detection, QueryType
from app.services.fakedata import Seeded, checksum_for, seed_for, sources_breakdown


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
    """Добавляет метрики и упаковывает payload в Report."""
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


def _build_phone(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(8, 64)
    messengers = ", ".join(r.sample(fd.MESSENGERS, r.randint(2, 3)))
    return {
        "header": f"📱 Телефон: <code>{fd.mask_phone(det.normalized)}</code>",
        "open": [
            f"📡 Оператор: <b>{r.choice(fd.OPERATORS)}</b>",
            f"🌍 Регион: <b>{r.choice(fd.REGIONS)}</b>",
            f"🎂 Примерный возраст: <b>{r.randint(18, 65)}</b>",
            f"💬 Мессенджеры: {messengers}",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Паспорт", "masked": fd.mask_passport(r), "full": fd.full_passport(r)},
            {"label": "СНИЛС", "masked": fd.mask_snils(), "full": fd.full_snils(r)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
            {"label": "Карта", "masked": fd.mask_card(r), "full": fd.full_card(r)},
        ],
        "total": total,
        "source_names": ["Операторы", "Мессенджеры", "Утечки", "Гос. реестры"],
        "similar": [f"✉️ {fd.mask_email(r)}", f"👤 @{s.fake.user_name()}"],
    }


def _build_email(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(4, 15)
    leaks = ", ".join(
        f"{name} ({r.randint(2014, 2024)})" for name in r.sample(fd.LEAK_SERVICES, 3)
    )
    return {
        "header": f"✉️ Email: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"🧨 Найден в утечках: <b>{total}</b>",
            f"📋 Источники: {leaks}",
            f"🛡 Уровень риска: <b>{r.choice(['низкий', 'средний', 'высокий'])}</b>",
            f"🔗 Связанных аккаунтов: <b>{r.randint(1, 9)}</b>",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": fd.mask_random_phone(r), "full": fd.full_phone(r)},
            {"label": "Паспорт", "masked": fd.mask_passport(r), "full": fd.full_passport(r)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
        ],
        "total": total,
        "source_names": ["Утечки", "Почтовые сервисы", "Соцсети", "Архивы"],
        "similar": [f"📱 {fd.mask_random_phone(r)}", f"👤 @{s.fake.user_name()}"],
    }


def _build_username(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(5, 34)
    platforms = ", ".join(r.sample(fd.PLATFORMS, r.randint(2, 4)))
    return {
        "header": f"👤 Ник: <code>@{html.escape(det.normalized)}</code>",
        "open": [
            f"🌐 Найден на платформах: <b>{total}</b>",
            f"📱 Платформы: {platforms}",
            f"🎂 Примерный возраст: <b>{r.randint(16, 45)}</b>",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": fd.mask_random_phone(r), "full": fd.full_phone(r)},
            {"label": "Email", "masked": fd.mask_email(r), "full": fd.full_email(s)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
        ],
        "total": total,
        "source_names": ["Соцсети", "Форумы", "Утечки", "Индексы"],
        "similar": [f"✉️ {fd.mask_email(r)}", f"📱 {fd.mask_random_phone(r)}"],
    }


def _build_name(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(3, 19)
    return {
        "header": f"🧾 ФИО: <code>{html.escape(det.raw.strip())}</code>",
        "open": [
            f"🌍 Возможный регион: <b>{r.choice(fd.REGIONS)}</b>",
            f"🎂 Примерный возраст: <b>{r.randint(20, 70)}</b>",
            f"📇 Совпадений в базе: <b>{total}</b>",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Телефон", "masked": fd.mask_random_phone(r), "full": fd.full_phone(r)},
            {"label": "Паспорт", "masked": fd.mask_passport(r), "full": fd.full_passport(r)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
        ],
        "total": max(total, 3),
        "source_names": ["Гос. реестры", "Соцсети", "Утечки", "Телефония"],
        "similar": [f"📱 {fd.mask_random_phone(r)}", f"✉️ {fd.mask_email(r)}"],
    }


def _build_plate(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(3, 41)
    return {
        "header": f"🚗 Госномер: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"🏷 Марка/модель: <b>{r.choice(fd.CAR_BRANDS)}</b>",
            f"🎨 Цвет: <b>{r.choice(fd.COLORS)}</b>",
            f"📅 Год выпуска: <b>{r.randint(2005, 2024)}</b>",
            f"🌍 Регион регистрации: <b>{r.choice(fd.REGIONS)}</b>",
            f"📚 Записей в истории: <b>{total}</b>",
        ],
        "locked": [
            {"label": "Владелец", "masked": fd.mask_name(s), "full": fd.full_name(s)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
            {"label": "VIN", "masked": f"{'*' * 14}{r.randint(10, 99)}", "full": fd.full_vin(r)},
        ],
        "total": total,
        "source_names": ["ГИБДД", "Страховщики", "Сервисы", "Утечки"],
        "similar": [f"🧾 {fd.mask_name(s)}", f"📱 {fd.mask_random_phone(r)}"],
    }


def _build_ipv4(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(4, 12)
    return {
        "header": f"🌐 IP-адрес: <code>{html.escape(det.normalized)}</code>",
        "open": [
            f"📡 Провайдер: <b>{r.choice(fd.PROVIDERS)}</b>",
            f"🌍 Регион: <b>{r.choice(fd.REGIONS)}</b>",
            f"🏙 Город: <b>{s.fake.city()}</b>",
            f"🔢 ASN: <b>AS{r.randint(1000, 65000)}</b>",
            f"🔌 Тип подключения: <b>{r.choice(['GPON', 'Ethernet', 'LTE', 'ADSL'])}</b>",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Точный адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
            {"label": "Устройств в сети", "masked": "**", "full": str(r.randint(1, 9))},
            {"label": "GPS", "masked": "50.***, 30.***", "full": fd.full_gps(r)},
        ],
        "total": total,
        "source_names": ["RIR", "DNS", "Сканеры", "Утечки"],
        "similar": [f"🌐 {fd.full_ip(r)}", f"📱 {fd.mask_random_phone(r)}"],
    }


def _build_url(det: Detection, s: Seeded) -> dict:
    r = s.rng
    total = r.randint(6, 40)
    domain = html.escape(det.normalized)
    return {
        "header": f"🔗 Ссылка: <code>{domain}</code>",
        "open": [
            f"🏢 Регистратор: <b>{r.choice(['REG.RU', 'RU-CENTER', 'GoDaddy', 'Namecheap'])}</b>",
            f"📅 Создан: <b>{r.randint(2008, 2023)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}</b>",
            f"⏳ Истекает: <b>{r.randint(2026, 2029)}-{r.randint(1, 12):02d}</b>",
            f"🛡 Приватность: <b>{r.choice(['включена', 'частично', 'выключена'])}</b>",
            f"🖥 Хостинг: <b>{s.fake.company()}</b> · {fd.full_ip(r)} · <b>AS{r.randint(1000, 65000)}</b>",
            f"🔒 SSL: <b>{r.choice(['Let’s Encrypt', 'DigiCert', 'GlobalSign'])}</b> до {r.randint(2026, 2027)}",
            f"🧩 Стек: {r.choice(['Nginx + PHP', 'Apache + WordPress', 'Node.js', 'Cloudflare + React'])}",
        ],
        "locked": [
            {"label": "Контакты админа", "masked": fd.mask_email(r), "full": fd.full_email(s)},
            {"label": "Владелец домена", "masked": fd.mask_name(s), "full": fd.full_name(s)},
            {"label": "Панель сервера", "masked": "https://***/admin", "full": f"https://{det.normalized}/admin"},
        ],
        "total": total,
        "source_names": ["WHOIS", "DNS", "SSL", "Архивы", "Упоминания"],
        "similar": [f"🌐 {fd.full_ip(r)}", f"📱 {fd.mask_random_phone(r)}"],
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


def build_report(detection: Detection) -> Report:
    """Строит детерминированный payload для распознанного запроса."""
    if detection.kind not in _BUILDERS or not detection.normalized:
        raise ValueError("Невозможно сформировать отчёт для нераспознанного запроса")

    seed_key = f"{detection.kind.value}:{detection.normalized}"
    seeded = Seeded(seed_for(seed_key))
    payload = _BUILDERS[detection.kind](detection, seeded)
    payload["kind"] = detection.kind.value
    source_names = payload.pop("source_names")
    return assemble(payload, seed_key, seeded, source_names, int(payload["total"]))
