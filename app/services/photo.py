"""Фото-движок: «обратный поиск» по метаданным файла на единой персоне."""
from __future__ import annotations

from app.services import fakedata as fd
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble
from app.services.persona import build_persona


def build_photo(
    file_unique_id: str,
    file_size: int | None,
    width: int | None,
    height: int | None,
) -> Report:
    seed_key = f"photo:{file_unique_id}:{width}x{height}:{file_size}"
    seeded = Seeded(seed_for(seed_key))
    rng = seeded.rng
    persona = build_persona(seed_for(seed_key + "|persona"))
    total = rng.randint(3, 18)
    size_kb = f"{(file_size or 0) / 1024:.0f} КБ"
    resolution = f"{width or 0}×{height or 0}"
    camera = rng.choice(fd.CAMERAS)
    shot_date = f"20{rng.randint(18, 25)}-{rng.randint(1, 12):02d}"
    profiles = ", ".join("@" + handle for handle in persona.handles[:3])

    payload = {
        "kind": "photo",
        "header": "🖼 Фото-движок: обратный поиск изображения",
        "open": [
            f"🖼 Разрешение: <b>{resolution}</b> · 📦 <b>{size_kb}</b>",
            f"🧑 Лиц обнаружено: <b>{rng.randint(1, 4)}</b>",
            f"🎯 Совпадений в индексе: <b>{total}</b>",
            f"🌍 Вероятные локации: <b>{persona.city}</b>, <b>{persona.region}</b>",
            f"📷 Камера (EXIF): <b>{camera}</b>",
            f"📅 Съёмка (EXIF): <b>{shot_date}</b>",
            f"🕓 Индекс обновлён: <b>{persona.activity}</b>",
        ],
        "locked": [
            {"label": "Точные профили", "masked": "***", "full": profiles},
            {"label": "Имя", "masked": persona.mask_name(), "full": persona.full_name},
            {"label": "GPS", "masked": persona.mask_gps(), "full": persona.gps},
            {"label": "Устройство", "masked": "***", "full": camera},
        ],
        "total": total,
        "similar": [f"🔗 {','.join('@' + h for h in persona.handles[:2])}", f"🧬 {persona.mask_name()}"],
        "identity": persona.identity(),
    }
    return assemble(
        payload,
        seed_key,
        seeded,
        ["Индекс изображений", "Соцсети", "Гео-базы", "EXIF"],
        total,
    )
