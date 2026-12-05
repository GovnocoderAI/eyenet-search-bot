"""Распознавание типа запроса регулярными выражениями."""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum


class QueryType(str, Enum):
    PHONE = "phone"
    EMAIL = "email"
    USERNAME = "username"
    NAME = "name"
    PLATE = "plate"
    IPV4 = "ipv4"
    URL = "url"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Detection:
    kind: QueryType
    normalized: str
    raw: str


_PLATE_LETTERS = "АВЕКМНОРСТУХ"
_FIO_RE = re.compile(
    r"^[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?(?:\s+[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?){1,2}$"
)
_PLATE_RE = re.compile(rf"^[{_PLATE_LETTERS}]\d{{3}}[{_PLATE_LETTERS}]{{2}}\d{{2,3}}$")
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
_USERNAME_RE = re.compile(r"^@?[A-Za-z][A-Za-z0-9_]{4,31}$")
_CYR_NICK_RE = re.compile(r"^[А-Яа-яЁё][А-Яа-яЁё0-9_]{2,31}$")
_URL_RE = re.compile(r"^(?:https?://|www\.)\S+$", re.IGNORECASE)
_SOCIAL_RE = re.compile(
    r"^(?:t\.me|telegram\.me|vk\.com|instagram\.com|github\.com|youtube\.com|youtu\.be)/\S+$",
    re.IGNORECASE,
)
_DOMAIN_RE = re.compile(
    r"^(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,}$"
)


def _normalize_phone(raw: str) -> str | None:
    cleaned = raw.strip()
    if not re.fullmatch(r"[+\d\s()\-]+", cleaned):
        return None
    digits = re.sub(r"\D", "", cleaned)
    if cleaned.startswith("+"):
        if len(digits) == 11 and digits.startswith("7"):
            return "+" + digits
        return None
    if len(digits) == 11 and digits[0] in "78":
        return "+7" + digits[1:]
    if len(digits) == 10:
        return "+7" + digits
    return None


def _is_ipv4(value: str) -> bool:
    parts = value.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit() or not 0 <= int(part) <= 255:
            return False
        if len(part) > 1 and part[0] == "0":
            return False
    return True


def normalize_url(value: str) -> str:
    text = value.strip()
    if not re.match(r"^https?://", text, re.IGNORECASE):
        text = "https://" + text
    return text.rstrip("/").lower()


def detect_link(value: str) -> Detection:
    """Распознаёт ссылку/домен (для инструмента «По ссылке»)."""
    text = (value or "").strip()
    if not text:
        return Detection(QueryType.UNKNOWN, "", value)
    if _URL_RE.fullmatch(text) or _SOCIAL_RE.fullmatch(text) or _DOMAIN_RE.fullmatch(text):
        return Detection(QueryType.URL, normalize_url(text), value)
    return Detection(QueryType.UNKNOWN, "", value)


def detect(raw: str) -> Detection:
    """Классифицирует запрос и возвращает нормализованное значение для seed."""
    query = (raw or "").strip()
    if not query:
        return Detection(QueryType.UNKNOWN, "", raw)

    collapsed = re.sub(r"\s+", " ", query)

    if _FIO_RE.fullmatch(collapsed):
        return Detection(QueryType.NAME, collapsed.lower(), raw)

    compact = re.sub(r"\s+", "", query).upper()
    if _PLATE_RE.fullmatch(compact):
        return Detection(QueryType.PLATE, compact, raw)

    phone = _normalize_phone(query)
    if phone is not None:
        return Detection(QueryType.PHONE, phone, raw)

    lowered = query.lower()
    if _EMAIL_RE.fullmatch(lowered):
        return Detection(QueryType.EMAIL, lowered, raw)

    if _is_ipv4(query):
        return Detection(QueryType.IPV4, query, raw)

    if _URL_RE.fullmatch(query) or _SOCIAL_RE.fullmatch(query):
        return Detection(QueryType.URL, normalize_url(query), raw)

    if _USERNAME_RE.fullmatch(query):
        return Detection(QueryType.USERNAME, query.lstrip("@").lower(), raw)

    if _CYR_NICK_RE.fullmatch(query):
        return Detection(QueryType.USERNAME, query.lower(), raw)

    return Detection(QueryType.UNKNOWN, "", raw)
