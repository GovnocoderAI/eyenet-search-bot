"""Справочники и утилиты для синтетических данных."""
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
STREETS = [
    "Ленина",
    "Советская",
    "Мира",
    "Гагарина",
    "Пушкина",
    "Чехова",
    "Кирова",
    "Победы",
    "Садовая",
    "Центральная",
    "Лесная",
    "Школьная",
    "Северная",
    "Заречная",
    "Молодёжная",
    "Солнечная",
]
CITY_REGIONS = [
    ("Москва", "Москва"),
    ("Санкт-Петербург", "Санкт-Петербург"),
    ("Казань", "Татарстан"),
    ("Новосибирск", "Новосибирская область"),
    ("Екатеринбург", "Свердловская область"),
    ("Краснодар", "Краснодарский край"),
    ("Нижний Новгород", "Нижегородская область"),
    ("Самара", "Самарская область"),
    ("Ростов-на-Дону", "Ростовская область"),
    ("Челябинск", "Челябинская область"),
    ("Уфа", "Башкортостан"),
    ("Пермь", "Пермский край"),
]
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
