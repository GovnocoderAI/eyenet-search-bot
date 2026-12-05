"""Детерминированные генераторы синтетических данных и маскирование.

Все значения синтетические. Один и тот же seed всегда даёт один и тот же набор.
"""
from __future__ import annotations

import hashlib
import random

from faker import Faker

SEP = "━━━━━━━━━━━━━━━━━━"

OPERATORS = ["МТС", "Билайн", "МегаФон", "Tele2", "Yota", "Тинькофф Мобайл"]
REGIONS = [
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
    "Самарская область",
    "Челябинская область",
]
CITIES = ["Москва", "Санкт-Петербург", "Казань", "Новосибирск", "Екатеринбург", "Краснодар", "Нижний Новгород", "Самара"]
MESSENGERS = ["Telegram", "WhatsApp", "Viber", "Signal", "Discord"]
PROVIDERS = ["Ростелеком", "МТС", "Билайн", "МегаФон", "Дом.ру", "ТТК", "ЭР-Телеком"]
LEAK_SERVICES = [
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
    "TicketHub",
    "LoyaltyOne",
]
PLATFORMS = [
    "Telegram",
    "VK",
    "OK",
    "TikTok",
    "GitHub",
    "Steam",
    "Pinterest",
    "Discord",
    "YouTube",
    "Twitch",
]
CAR_BRANDS = [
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
COLORS = ["чёрный", "белый", "серебристый", "серый", "синий", "красный", "коричневый"]
CAMERAS = ["Canon EOS 90D", "Nikon D7500", "Sony A7 III", "iPhone 15 Pro", "Samsung Galaxy S24", "Xiaomi 14"]
VIN_ALPHABET = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"


def seed_for(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest(), 16)


def checksum_for(*parts: str) -> str:
    digest = hashlib.sha256(("rpt:" + "|".join(parts)).encode("utf-8")).hexdigest()
    return digest[:6].upper()


class Seeded:
    """Faker + random, засеянные одним и тем же значением."""

    def __init__(self, seed: int):
        self.fake = Faker("ru_RU")
        self.fake.seed_instance(seed)
        self.rng = random.Random(seed)


# ---------------------------------------------------------------- маски


def mask_phone(normalized: str) -> str:
    digits = "".join(ch for ch in normalized if ch.isdigit())
    head = digits[1] if len(digits) > 1 else "9"
    tail = digits[-2:] if len(digits) >= 2 else "00"
    return f"+7 {head}** ***-**-{tail}"


def mask_random_phone(rng: random.Random) -> str:
    return f"+7 {rng.randint(1, 9)}** ***-**-{rng.randint(10, 99):02d}"


def mask_passport(rng: random.Random) -> str:
    return f"{rng.randint(10, 99)}** ******"


def mask_card(rng: random.Random) -> str:
    return f"**** **** **** {rng.randint(10, 99):02d}"


def mask_snils() -> str:
    return "***-***-*** **"


def mask_address(rng: random.Random) -> str:
    letter = rng.choice("АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ")
    return f"ул. {letter}*****, д. **"


def mask_email(rng: random.Random) -> str:
    domain = rng.choice(["mail.ru", "yandex.ru", "gmail.com", "bk.ru"])
    return f"{rng.choice('abcdefghijklmnopqrstuvwxyz')}*****@{domain}"


def mask_name(seeded: Seeded) -> str:
    parts = seeded.fake.name().split()
    if len(parts) >= 3:
        return f"{parts[0][0]}*** {parts[1][0]}.{parts[2][0]}."
    if len(parts) == 2:
        return f"{parts[0][0]}*** {parts[1][0]}."
    return "***"


# ---------------------------------------------------------------- полные значения


def full_passport(rng: random.Random) -> str:
    return f"{rng.randint(10, 99)} {rng.randint(10, 99)} {rng.randint(100000, 999999)}"


def full_snils(rng: random.Random) -> str:
    return (
        f"{rng.randint(100, 999)}-{rng.randint(100, 999)}-"
        f"{rng.randint(100, 999)} {rng.randint(10, 99)}"
    )


def full_address(seeded: Seeded) -> str:
    return (
        f"г. {seeded.fake.city()}, ул. {seeded.fake.street_name()}, "
        f"д. {seeded.rng.randint(1, 120)}, кв. {seeded.rng.randint(1, 300)}"
    )


def full_card(rng: random.Random) -> str:
    groups = [f"{rng.randint(1000, 9999)}" for _ in range(4)]
    return " ".join(groups)


def full_phone(rng: random.Random) -> str:
    return (
        f"+7 {rng.randint(900, 999)} {rng.randint(100, 999)}-"
        f"{rng.randint(10, 99)}-{rng.randint(10, 99)}"
    )


def full_email(seeded: Seeded) -> str:
    return seeded.fake.email()


def full_vin(rng: random.Random) -> str:
    return "".join(rng.choice(VIN_ALPHABET) for _ in range(17))


def full_name(seeded: Seeded) -> str:
    return seeded.fake.name()


def full_gps(rng: random.Random) -> str:
    return f"{rng.uniform(50.0, 60.0):.5f}, {rng.uniform(30.0, 45.0):.5f}"


def full_ip(rng: random.Random) -> str:
    return f"{rng.randint(1, 223)}.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"


def activity(rng: random.Random) -> str:
    choice = rng.randint(0, 3)
    if choice == 0:
        return "сегодня"
    if choice == 1:
        return f"{rng.randint(1, 6)} дн. назад"
    if choice == 2:
        return f"{rng.randint(1, 5)} нед. назад"
    return f"{rng.randint(1, 11)} мес. назад"


def sources_breakdown(rng: random.Random, total: int, names: list[str]) -> list[list]:
    """Разбивает общее число находок на несколько источников."""
    remaining = total
    result: list[list] = []
    for index, name in enumerate(names):
        if index == len(names) - 1:
            count = max(0, remaining)
        else:
            count = rng.randint(0, max(0, remaining))
            remaining -= count
        result.append([name, count])
    return result
