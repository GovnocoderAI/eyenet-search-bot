"""Анализ текстовых файлов: реальный парсинг содержимого + синтетические совпадения."""
from __future__ import annotations

import hashlib
import html
import re

from app.services.detector import QueryType, detect
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble
from app.services.persona import build_persona, mask_email_str, mask_phone_str

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(
    r"(?<![\d+])(?:\+7|8|7)[\s\-()]*\d{3}[\s\-()]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}(?!\d)"
)
_URL_RE = re.compile(r"https?://[^\s<>\"')]+")
_USERNAME_RE = re.compile(r"(?<!\w)@[A-Za-z][A-Za-z0-9_]{4,31}")
_IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_PLATE_RE = re.compile(r"\b[АВЕКМНОРСТУХ]\d{3}[АВЕКМНОРСТУХ]{2}\d{2,3}\b", re.IGNORECASE)
_FIO_RE = re.compile(
    r"\b[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?[ \t]+[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?"
    r"(?:[ \t]+[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?)?\b"
)
_CARD_RE = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")

_LABELS = {
    "phone": "📱 Телефоны",
    "email": "✉️ Email",
    "username": "👤 Ники",
    "url": "🔗 Ссылки",
    "ipv4": "🌐 IP",
    "plate": "🚗 Госномера",
    "name": "🧾 ФИО",
    "card": "💳 Карты",
}
_ORDER = ["phone", "email", "username", "url", "ipv4", "plate", "name", "card"]


def extract_entities(text: str) -> dict[str, list[str]]:
    """Извлекает сущности из текста. Возвращает kind -> список уникальных значений."""
    found: dict[str, set[str]] = {key: set() for key in _ORDER}

    for match in _EMAIL_RE.findall(text):
        found["email"].add(match.lower())

    for match in _PHONE_RE.findall(text):
        detection = detect(match)
        if detection.kind is QueryType.PHONE:
            found["phone"].add(detection.normalized)

    for match in _URL_RE.findall(text):
        found["url"].add(match.rstrip(".,);").lower())

    for match in _USERNAME_RE.findall(text):
        found["username"].add(match.lstrip("@").lower())

    for match in _IP_RE.findall(text):
        if detect(match).kind is QueryType.IPV4:
            found["ipv4"].add(match)

    for match in _PLATE_RE.findall(text):
        found["plate"].add(match.upper())

    for match in _FIO_RE.findall(text):
        if detect(match.strip()).kind is QueryType.NAME:
            found["name"].add(match.strip())

    for match in _CARD_RE.findall(text):
        digits = re.sub(r"\D", "", match)
        if 13 <= len(digits) <= 19:
            found["card"].add(digits)

    return {key: sorted(values)[:50] for key, values in found.items() if values}


def _anchor_identity(entities: dict[str, list[str]]) -> dict[str, str]:
    if entities.get("name"):
        return {"name": entities["name"][0]}
    if entities.get("phone"):
        return {"phone": entities["phone"][0]}
    if entities.get("email"):
        return {"email": entities["email"][0]}
    if entities.get("username"):
        return {"username": entities["username"][0]}
    return {}


def build_file_report(filename: str, size_bytes: int, text: str) -> Report:
    digest = hashlib.sha256(text.encode("utf-8", "ignore")).hexdigest()[:16]
    seed_key = f"file:{filename}:{size_bytes}:{digest}"
    seeded = Seeded(seed_for(seed_key))
    rng = seeded.rng

    entities = extract_entities(text)
    counts = {key: len(values) for key, values in entities.items()}
    total = sum(counts.values())
    line_count = text.count("\n") + 1 if text else 0

    persona = build_persona(
        seed_for(seed_key + "|persona"), **_anchor_identity(entities)
    )

    open_lines = [
        f"📄 Файл: <b>{html.escape(filename)}</b>",
        f"📦 Размер: <b>{size_bytes / 1024:.1f} КБ</b> · строк: <b>{line_count}</b>",
        f"🧩 Найдено сущностей: <b>{total}</b>",
    ]

    if not entities:
        open_lines.append("✅ Совпадений в базах не обнаружено")
    else:
        for key in _ORDER:
            values = entities.get(key, [])
            if not values:
                continue
            sample = values[0]
            if key == "card":
                sample = "**** **** **** " + sample[-2:]
            elif key == "phone":
                sample = mask_phone_str(sample)
            elif key == "email":
                sample = mask_email_str(sample)
            open_lines.append(
                f"{_LABELS[key]}: <b>{len(values)}</b> · напр. <code>{html.escape(sample)}</code>"
            )

    locked = []
    if total:
        locked = [
            {
                "label": "Полный список совпадений",
                "masked": f"{total} записей",
                "full": f"{total} записей в {rng.randint(3, 9)} базах",
            },
            {
                "label": "Связанные профили",
                "masked": "***",
                "full": ", ".join("@" + handle for handle in persona.handles[:3]),
            },
            {
                "label": "Риск утечки",
                "masked": "**/100",
                "full": f"{rng.randint(55, 99)}/100",
            },
        ]

    payload = {
        "kind": "file",
        "header": f"📄 Анализ текста: <code>{html.escape(filename)}</code>",
        "open": open_lines,
        "locked": locked,
        "total": total,
        "similar": [f"✉️ {persona.mask_email()}", f"📱 {persona.mask_phone()}"] if total else [],
        "identity": persona.identity(),
    }
    return assemble(
        payload,
        seed_key,
        seeded,
        ["Регулярные выражения", "Базы утечек", "Индексы"],
        total,
    )
