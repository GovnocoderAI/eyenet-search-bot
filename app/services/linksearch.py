"""Инструмент «По ссылке»: WHOIS/хостинг/SSL (синтетика)."""
from __future__ import annotations

import html

from app.services import fakedata as fd
from app.services.detector import Detection
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble


def build_link(detection: Detection) -> Report:
    seed_key = f"link:{detection.normalized}"
    s = Seeded(seed_for(seed_key))
    r = s.rng
    total = r.randint(6, 40)
    domain = html.escape(detection.normalized)

    payload = {
        "kind": "link",
        "header": f"🔗 Анализ ссылки: <code>{domain}</code>",
        "open": [
            f"🏢 Регистратор: <b>{r.choice(['REG.RU', 'RU-CENTER', 'GoDaddy', 'Namecheap'])}</b>",
            f"📅 Создан: <b>{r.randint(2008, 2023)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}</b>",
            f"⏳ Истекает: <b>{r.randint(2026, 2029)}-{r.randint(1, 12):02d}</b>",
            f"🛡 Приватность WHOIS: <b>{r.choice(['включена', 'частично', 'выключена'])}</b>",
            f"🖥 Хостинг: <b>{s.fake.company()}</b> · {fd.full_ip(r)} · <b>AS{r.randint(1000, 65000)}</b>",
            f"🔒 SSL: <b>{r.choice(['Let’s Encrypt', 'DigiCert', 'GlobalSign'])}</b> до {r.randint(2026, 2028)}",
            f"🧩 Стек: {r.choice(['Nginx + PHP', 'Apache + WordPress', 'Node.js', 'Cloudflare + React'])}",
            f"💬 Упоминаний в сети: <b>{r.randint(3, 220)}</b>",
        ],
        "locked": [
            {"label": "Контакты админа", "masked": fd.mask_email(r), "full": fd.full_email(s)},
            {"label": "Владелец домена", "masked": fd.mask_name(s), "full": fd.full_name(s)},
            {
                "label": "Панель сервера",
                "masked": "https://***/admin",
                "full": f"https://{detection.normalized}/admin",
            },
        ],
        "total": total,
        "similar": [f"🌐 {fd.full_ip(r)}", f"📱 {fd.mask_random_phone(r)}"],
    }
    return assemble(
        payload,
        seed_key,
        s,
        ["WHOIS", "DNS", "SSL", "Архивы", "Упоминания"],
        total,
    )
