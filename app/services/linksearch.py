"""Инструмент «По ссылке» на единой персоне: WHOIS/хостинг/SSL (синтетика)."""
from __future__ import annotations

import html

from app.services import fakedata as fd
from app.services.detector import Detection
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble
from app.services.persona import build_persona


def build_link(detection: Detection) -> Report:
    seed_key = f"link:{detection.normalized}"
    seeded = Seeded(seed_for(seed_key))
    rng = seeded.rng
    persona = build_persona(seed_for(seed_key + "|persona"))
    total = rng.randint(6, 40)
    domain = html.escape(detection.normalized)

    payload = {
        "kind": "link",
        "header": f"🔗 Анализ ссылки: <code>{domain}</code>",
        "open": [
            f"🏢 Регистратор: <b>{rng.choice(['REG.RU', 'RU-CENTER', 'GoDaddy', 'Namecheap'])}</b>",
            f"📅 Создан: <b>{rng.randint(2008, 2023)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}</b>",
            f"⏳ Истекает: <b>{rng.randint(2026, 2029)}-{rng.randint(1, 12):02d}</b>",
            f"🛡 Приватность WHOIS: <b>{rng.choice(['включена', 'частично', 'выключена'])}</b>",
            f"🖥 Хостинг: <b>{persona.region}</b> · AS{rng.randint(1000, 65000)}",
            f"🔒 SSL: <b>{rng.choice(['Let’s Encrypt', 'DigiCert', 'GlobalSign'])}</b> до {rng.randint(2026, 2028)}",
            f"🧩 Стек: {rng.choice(['Nginx + PHP', 'Apache + WordPress', 'Node.js', 'Cloudflare + React'])}",
            f"💬 Упоминаний в сети: <b>{rng.randint(3, 220)}</b>",
        ],
        "locked": [
            {"label": "Контакты админа", "masked": persona.mask_email(), "full": persona.email},
            {"label": "Владелец домена", "masked": persona.mask_name(), "full": persona.full_name},
            {
                "label": "Панель сервера",
                "masked": "https://***/admin",
                "full": f"https://{detection.normalized}/admin",
            },
        ],
        "total": total,
        "similar": [f"📱 {persona.mask_phone()}", f"✉️ {persona.mask_email()}"],
        "identity": persona.identity(),
    }
    return assemble(
        payload,
        seed_key,
        seeded,
        ["WHOIS", "DNS", "SSL", "Архивы", "Упоминания"],
        total,
    )
