"""Модуль деанонимизации (синтетика, детерминированно)."""
from __future__ import annotations

import html

from app.services import fakedata as fd
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble


def build_deanon(query: str) -> Report:
    text = (query or "").strip()
    seed_key = f"deanon:{text.lower()}"
    s = Seeded(seed_for(seed_key))
    r = s.rng
    total = r.randint(4, 24)
    platforms = ", ".join(r.sample(fd.PLATFORMS, r.randint(3, 5)))
    aliases = ", ".join("@" + s.fake.user_name() for _ in range(r.randint(2, 4)))

    payload = {
        "kind": "deanon",
        "header": f"🧬 Деанонимизация: <code>{html.escape(text)}</code>",
        "open": [
            f"🧑 Предполагаемое лицо: <b>{fd.mask_name(s)}</b>",
            f"🎂 Возраст: <b>{r.randint(18, 60)}</b>",
            f"🏙 Текущий город: <b>{r.choice(fd.CITIES)}</b>",
            f"🕸 Платформы: {platforms}",
            f"🔗 Алиасы: {aliases}",
            f"🕓 Активность: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "ФИО", "masked": fd.mask_name(s), "full": fd.full_name(s)},
            {"label": "Телефон", "masked": fd.mask_random_phone(r), "full": fd.full_phone(r)},
            {"label": "Адрес", "masked": fd.mask_address(r), "full": fd.full_address(s)},
            {"label": "Паспорт", "masked": fd.mask_passport(r), "full": fd.full_passport(r)},
        ],
        "total": total,
        "similar": [f"📱 {fd.mask_random_phone(r)}", f"✉️ {fd.mask_email(r)}"],
    }
    return assemble(
        payload,
        seed_key,
        s,
        ["Соцсети", "Форумы", "Утечки", "Телефония", "Гос. реестры"],
        total,
    )
