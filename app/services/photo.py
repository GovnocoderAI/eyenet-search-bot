"""Фото-движок: «обратный поиск» по метаданным файла (синтетика)."""
from __future__ import annotations

from app.services import fakedata as fd
from app.services.fakedata import Seeded, seed_for
from app.services.generator import Report, assemble


def build_photo(
    file_unique_id: str,
    file_size: int | None,
    width: int | None,
    height: int | None,
) -> Report:
    seed_key = f"photo:{file_unique_id}:{width}x{height}:{file_size}"
    s = Seeded(seed_for(seed_key))
    r = s.rng
    total = r.randint(3, 18)
    size_kb = f"{(file_size or 0) / 1024:.0f} КБ"
    resolution = f"{width or 0}×{height or 0}"

    payload = {
        "kind": "photo",
        "header": "🖼 Фото-движок: обратный поиск изображения",
        "open": [
            f"🖼 Разрешение: <b>{resolution}</b> · 📦 <b>{size_kb}</b>",
            f"🧑 Лиц обнаружено: <b>{r.randint(1, 4)}</b>",
            f"🎯 Совпадений в индексе: <b>{total}</b>",
            f"🌍 Вероятные локации: <b>{r.choice(fd.CITIES)}</b>, <b>{r.choice(fd.REGIONS)}</b>",
            f"📷 Камера (EXIF): <b>{r.choice(fd.CAMERAS)}</b>",
            f"📅 Съёмка (EXIF): <b>20{r.randint(18, 25)}-{r.randint(1, 12):02d}</b>",
            f"🕓 Индекс обновлён: <b>{fd.activity(r)}</b>",
        ],
        "locked": [
            {"label": "Точные профили", "masked": "***", "full": ", ".join("@" + s.fake.user_name() for _ in range(3))},
            {"label": "GPS", "masked": "50.***, 30.***", "full": fd.full_gps(r)},
            {"label": "Устройство", "masked": "***", "full": r.choice(fd.CAMERAS)},
            {"label": "Дата и время", "masked": "20**-**-** **:**", "full": f"20{r.randint(18, 25)}-{r.randint(1,12):02d}-{r.randint(1,28):02d} {r.randint(0,23):02d}:{r.randint(0,59):02d}"},
        ],
        "total": total,
        "similar": [f"👤 @{s.fake.user_name()}", f"🧬 {fd.mask_name(s)}"],
    }
    return assemble(
        payload,
        seed_key,
        s,
        ["Индекс изображений", "Соцсети", "Гео-базы", "EXIF"],
        total,
    )
