"""Рендеринг payload-отчёта в HTML (с учётом разблокировки/премиума)."""
from __future__ import annotations

SEP = "━━━━━━━━━━━━━━━━━━"


def render_report(
    report_id: str,
    payload: dict,
    *,
    revealed: bool = False,
    premium: bool = False,
    created_at: str | None = None,
) -> str:
    unlock = revealed or premium
    lines: list[str] = [f"<b>🛰 ОТЧЁТ {report_id}</b>", SEP, str(payload.get("header", ""))]

    meta: list[str] = []
    if created_at:
        meta.append(f"🕒 {created_at}")
    meta.append(f"🎯 Confidence: <b>{int(payload.get('confidence', 0))}%</b>")
    meta.append(f"⚠️ Risk: <b>{int(payload.get('risk', 0))}/100</b>")
    lines.append(" · ".join(meta))
    lines.append(SEP)

    if payload.get("open"):
        lines.extend(str(item) for item in payload["open"])

    locked = payload.get("locked") or []
    if locked:
        lines.append("")
        if unlock:
            lines.append("<b>🔓 Закрытые данные — открыто</b>")
            for field in locked:
                lines.append(f"• {field['label']}: <b>{field['full']}</b>")
        else:
            lines.append("<b>🔒 Закрытые данные</b>")
            for field in locked:
                lines.append(
                    f"🔒 {field['label']}: {field['masked']} — <i>Доступно в Premium</i>"
                )

    sources = payload.get("sources") or []
    if sources:
        lines.append("")
        lines.append(
            "📚 Источники: " + " · ".join(f"{name} {count}" for name, count in sources)
        )

    aggregates = payload.get("aggregates")
    if aggregates:
        lines.append(
            "🧮 Найдено: <b>{found}</b> · Уникальных: <b>{unique}</b> · "
            "Пересечений: <b>{inter}</b> · Риск-индекс: <b>{risk}</b>".format(
                found=aggregates.get("found", 0),
                unique=aggregates.get("unique", 0),
                inter=aggregates.get("intersections", 0),
                risk=aggregates.get("risk_sum", 0),
            )
        )

    similar = payload.get("similar") or []
    if similar:
        lines.append("")
        lines.append("🔗 Связанные: " + " · ".join(str(item) for item in similar))

    total = int(payload.get("total", 0))
    shown_locked = len(locked) if unlock else min(3, len(locked))
    displayed = len(payload.get("open") or []) + shown_locked
    if total:
        displayed = min(displayed, total)

    lines.append(SEP)
    lines.append(f"📊 Всего записей: <b>{total}</b> · Показано {displayed} из {total}")
    if premium:
        lines.append("✅ <b>Premium активен — полный доступ</b>")
    elif unlock:
        lines.append("🔓 <b>Скрытые поля открыты для этого отчёта</b>")
    else:
        lines.append("🔓 <b>Полный отчёт — в Premium</b>")
    return "\n".join(lines)
