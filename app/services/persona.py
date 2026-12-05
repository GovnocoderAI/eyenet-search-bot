"""Единый синтетический профиль (персона) и маскирование.

Ключевая идея: все поля отчёта выводятся из одной персоны, поэтому имя, ники,
email, телефон, адрес, паспорт и связанные аккаунты согласованы между собой,
а маски являются производными от тех же самых полных значений.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

from faker import Faker

from app.services import fakedata as fd

_TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}
_EMAIL_DOMAINS = ["mail.ru", "yandex.ru", "gmail.com", "bk.ru", "list.ru", "inbox.ru"]


def translit(text: str) -> str:
    return "".join(_TRANSLIT.get(ch, ch) for ch in (text or "").lower())


def _digits(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def _format_phone(value: str) -> str:
    d = _digits(value)
    if len(d) == 11 and d[0] in "78":
        d = "7" + d[1:]
    elif len(d) == 10:
        d = "7" + d
    if len(d) == 11 and d[0] == "7":
        return f"+7 {d[1:4]} {d[4:7]}-{d[7:9]}-{d[9:11]}"
    return "+7 900 000-00-00"


def _gen_phone(rng: random.Random) -> str:
    return "79" + "".join(str(rng.randint(0, 9)) for _ in range(9))


def _clean_handle(value: str) -> str:
    handle = (value or "").strip().lstrip("@").lower()
    handle = re.sub(r"[^a-zа-яё0-9_.]", "", handle)
    return handle[:32]


def _handle_variants(base: str, rng: random.Random) -> list[str]:
    base = _clean_handle(base) or "user" + str(rng.randint(10000, 99999))
    candidates = [
        base,
        base + str(rng.randint(1, 99)),
        base + "_" + str(rng.randint(10, 99)),
        "the_" + base,
        base.replace("_", "."),
        base + "_official",
    ]
    handles: list[str] = []
    for candidate in candidates:
        handle = _clean_handle(candidate)
        if 5 <= len(handle) <= 32 and handle not in handles:
            handles.append(handle)
    return handles[:4] or [base]


def _base_username(*parts: str, rng: random.Random) -> str:
    raw = "_".join(translit(part) for part in parts)
    raw = re.sub(r"[^a-z0-9_]", "", raw)
    if not raw or not raw[0].isalpha():
        raw = "user" + raw
    raw = raw[:26]
    if len(raw) < 5:
        raw = (raw + "user")[:5]
    if rng.random() < 0.5:
        raw = raw + str(rng.randint(1, 99))
    return raw[:32]


# ---------------------------------------------------------------- маски (из строк)


def mask_phone_str(value: str) -> str:
    d = _digits(value)
    if len(d) >= 11:
        d = d[-11:]
    if len(d) == 10:
        d = "7" + d
    if len(d) == 11 and d[0] in "78":
        d = "7" + d[1:]
    head = d[1] if len(d) > 1 else "9"
    tail = d[-2:] if len(d) >= 2 else "00"
    return f"+7 {head}** ***-**-{tail}"


def mask_email_str(value: str) -> str:
    if "@" in (value or ""):
        local, domain = value.split("@", 1)
        local = local or "x"
        return f"{local[0]}*****@{domain}"
    return "*****@***"


def mask_name_str(value: str) -> str:
    parts = (value or "").split()
    if len(parts) >= 3:
        return f"{parts[0][0]}*** {parts[1][0]}.{parts[2][0]}."
    if len(parts) == 2:
        return f"{parts[0][0]}*** {parts[1][0]}."
    if parts:
        return f"{parts[0][0]}***"
    return "***"


def mask_address_str(value: str) -> str:
    match = re.search(r"ул\.\s*(?:ш\.|пр\.|пер\.|б-р\s*)?\s*([^\s,]+)", value or "")
    letter = match.group(1)[0] if match and match.group(1) else "Л"
    return f"ул. {letter}*****, д. **"


def mask_passport_str(value: str) -> str:
    d = _digits(value)
    series = d[:2] if len(d) >= 2 else "45"
    return f"{series}** ******"


def mask_card_str(value: str) -> str:
    d = _digits(value)
    return f"**** **** **** {d[-2:] if len(d) >= 2 else '00'}"


def mask_snils_str(value: str) -> str:
    return "***-***-*** **"


def mask_vin_str(value: str) -> str:
    v = re.sub(r"[^A-Z0-9]", "", (value or "").upper())
    tail = v[-2:] if len(v) >= 2 else "00"
    return f"{'*' * 15}{tail}"


def mask_gps_str(value: str) -> str:
    parts = [part.strip() for part in (value or "").split(",")]
    if len(parts) == 2 and len(parts[0]) >= 2 and len(parts[1]) >= 2:
        return f"{parts[0][:2]}.***, {parts[1][:2]}.***"
    return "50.***, 30.***"


# ---------------------------------------------------------------- персона


@dataclass(frozen=True)
class Persona:
    first: str
    last: str
    middle: str
    age: int
    city: str
    region: str
    phone: str
    email: str
    username: str
    passport: str
    snils: str
    card: str
    address: str
    vin: str
    gps: str
    activity: str
    platforms: list[str]
    handles: list[str]
    accounts: list[list[str]]

    @property
    def full_name(self) -> str:
        return f"{self.last} {self.first} {self.middle}"

    def mask_name(self) -> str:
        return mask_name_str(self.full_name)

    def mask_phone(self) -> str:
        return mask_phone_str(self.phone)

    def mask_email(self) -> str:
        return mask_email_str(self.email)

    def mask_address(self) -> str:
        return mask_address_str(self.address)

    def mask_passport(self) -> str:
        return mask_passport_str(self.passport)

    def mask_card(self) -> str:
        return mask_card_str(self.card)

    def mask_snils(self) -> str:
        return mask_snils_str(self.snils)

    def mask_vin(self) -> str:
        return mask_vin_str(self.vin)

    def mask_gps(self) -> str:
        return mask_gps_str(self.gps)

    def primary_handle(self) -> str:
        return self.handles[0] if self.handles else self.username

    def identity(self) -> dict:
        return {
            "name": self.full_name,
            "first": self.first,
            "last": self.last,
            "middle": self.middle,
            "age": self.age,
            "city": self.city,
            "region": self.region,
            "phone": self.phone,
            "email": self.email,
            "username": self.username,
            "handles": list(self.handles),
            "accounts": [list(item) for item in self.accounts],
            "address": self.address,
            "passport": self.passport,
            "snils": self.snils,
            "card": self.card,
            "vin": self.vin,
            "gps": self.gps,
        }


def _fake_names(fake: Faker, gender: str) -> tuple[str, str, str]:
    if gender == "male":
        return fake.first_name_male(), fake.middle_name_male(), fake.last_name_male()
    return fake.first_name_female(), fake.middle_name_female(), fake.last_name_female()


def build_persona(
    seed: int,
    *,
    phone: str | None = None,
    email: str | None = None,
    name: str | None = None,
    username: str | None = None,
) -> Persona:
    fake = Faker("ru_RU")
    fake.seed_instance(seed)
    rng = random.Random(seed ^ 0x5DEECE66D)

    gender = rng.choice(["male", "female"])
    first, middle, last = _fake_names(fake, gender)

    if name:
        parts = name.split()
        if len(parts) >= 3:
            last, first, middle = parts[0], parts[1], parts[2]
        elif len(parts) == 2:
            last, first = parts[0], parts[1]

    age = rng.randint(18, 65)
    city, region = rng.choice(fd.CITY_REGIONS)

    if username:
        base = _clean_handle(username) or _base_username(first, last, rng=rng)
        handles = _handle_variants(base, rng)
    else:
        base = _base_username(first, last, rng=rng)
        candidates = [
            base,
            _base_username(first, last, rng=rng),
            _base_username(last, first, rng=rng),
            base + "_" + str(rng.randint(1, 99)),
        ]
        handles = []
        for candidate in candidates:
            handle = _clean_handle(candidate)
            if handle and handle not in handles:
                handles.append(handle)
        if not handles:
            handles = ["user" + str(rng.randint(10000, 99999))]
        handles = handles[:4]

    if email:
        email_value = email.strip().lower()
    else:
        local = re.sub(r"[^a-z0-9._]", "", translit(base)) or base
        email_value = f"{local}@{rng.choice(_EMAIL_DOMAINS)}"

    phone_value = _format_phone(phone) if phone else _format_phone(_gen_phone(rng))

    passport = f"{rng.randint(10, 99):02d} {rng.randint(10, 99):02d} {rng.randint(100000, 999999):06d}"
    snils = (
        f"{rng.randint(100, 999):03d}-{rng.randint(100, 999):03d}-"
        f"{rng.randint(100, 999):03d} {rng.randint(10, 99):02d}"
    )
    card_digits = "4" + "".join(str(rng.randint(0, 9)) for _ in range(15))
    card = " ".join(card_digits[i : i + 4] for i in range(0, 16, 4))
    vin = "".join(rng.choice(fd.VIN_ALPHABET) for _ in range(17))
    address = (
        f"г. {city}, ул. {rng.choice(fd.STREETS)}, "
        f"д. {rng.randint(1, 120)}, кв. {rng.randint(1, 300)}"
    )
    gps = f"{rng.uniform(50.0, 60.0):.5f}, {rng.uniform(30.0, 45.0):.5f}"

    platforms = rng.sample(fd.PLATFORMS, rng.randint(2, 4))
    accounts = [[platform, handles[index % len(handles)]] for index, platform in enumerate(platforms)]

    return Persona(
        first=first,
        last=last,
        middle=middle,
        age=age,
        city=city,
        region=region,
        phone=phone_value,
        email=email_value,
        username=base,
        passport=passport,
        snils=snils,
        card=card,
        address=address,
        vin=vin,
        gps=gps,
        activity=fd.activity(rng),
        platforms=platforms,
        handles=handles,
        accounts=accounts,
    )
