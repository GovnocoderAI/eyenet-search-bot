"""Модуль деанонимизации на единой персоне (синтетика, детерминированно)."""
from __future__ import annotations

import html

from app.services.detector import QueryType, detect
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble
from app.services.persona import build_persona


def build_deanon(query: str) -> Report:
    text = (query or "").strip()
    seed_key = f"deanon:{text.lower()}"
    seeded = Seeded(seed_for(seed_key))
    rng = seeded.rng

    detection = detect(text)
    kwargs: dict[str, str] = {}
    if detection.kind is QueryType.PHONE:
        kwargs["phone"] = detection.normalized
    elif detection.kind is QueryType.EMAIL:
        kwargs["email"] = detection.normalized
    elif detection.kind is QueryType.USERNAME:
        kwargs["username"] = detection.normalized
    elif detection.kind is QueryType.NAME:
        kwargs["name"] = detection.raw.strip()

    persona = build_persona(seed_for(seed_key + "|persona"), **kwargs)
    total = rng.randint(4, 24)
    aliases = ", ".join("@" + handle for handle in persona.handles)

    payload = {
        "kind": "deanon",
        "header": f"🧬 Деанонимизация: <code>{html.escape(text)}</code>",
        "open": [
            f"🧑 Предполагаемое лицо: <b>{persona.mask_name()}</b>",
            f"🎂 Возраст: <b>{persona.age}</b>",
            f"🏙 Текущий город: <b>{persona.city}</b>",
            f"🕸 Платформы: {', '.join(persona.platforms)}",
            f"🔗 Алиасы: {aliases}",
            f"🕓 Активность: <b>{persona.activity}</b>",
        ],
        "locked": [
            {"label": "ФИО", "masked": persona.mask_name(), "full": persona.full_name},
            {"label": "Телефон", "masked": persona.mask_phone(), "full": persona.phone},
            {"label": "Адрес", "masked": persona.mask_address(), "full": persona.address},
            {"label": "Паспорт", "masked": persona.mask_passport(), "full": persona.passport},
        ],
        "total": total,
        "similar": [f"✉️ {persona.mask_email()}", f"📱 {persona.mask_phone()}"],
        "identity": persona.identity(),
    }
    return assemble(
        payload,
        seed_key,
        seeded,
        ["Соцсети", "Форумы", "Утечки", "Телефония", "Гос. реестры"],
        total,
    )
