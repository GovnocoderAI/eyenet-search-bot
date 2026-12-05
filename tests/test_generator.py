import re

import pytest

from app.services.detector import detect
from app.services.generator import build_report
from app.services.render import render_report

RPT = "#RPT-000001-ABC123"


def test_deterministic_same_query():
    first = build_report(detect("+79991234567"))
    second = build_report(detect("+79991234567"))
    assert first.payload == second.payload
    assert first.checksum == second.checksum
    assert first.total_found == second.total_found


@pytest.mark.parametrize(
    "value",
    [
        "+79991234567",
        "ivan.petrov@mail.ru",
        "@some_user",
        "Иванов Иван",
        "А123ВС77",
        "95.24.10.7",
        "https://example.com",
    ],
)
def test_deterministic_all_types(value):
    detection = detect(value)
    assert build_report(detection).payload == build_report(detection).payload


def test_different_queries_differ():
    first = build_report(detect("+79991234567"))
    second = build_report(detect("+79997654321"))
    assert first.payload != second.payload


def test_report_contains_masks_and_premium():
    report = build_report(detect("+79991234567"))
    text = render_report(RPT, report.payload)
    assert "🔒" in text
    assert "Premium" in text
    assert RPT in text


def test_no_raw_card_number_when_locked():
    for value in ["+79991234567", "ivan.petrov@mail.ru", "Иванов Иван Иванович"]:
        text = render_report(RPT, build_report(detect(value)).payload)
        assert not re.search(r"\b\d{4} \d{4} \d{4} \d{4}\b", text)


def test_unlock_reveals_full_values():
    report = build_report(detect("+79991234567"))
    locked_text = render_report(RPT, report.payload, revealed=False)
    open_text = render_report(RPT, report.payload, revealed=True)
    assert "🔒" in locked_text
    assert "🔓" in open_text
    assert re.search(r"\d{2} \d{2} \d{6}", open_text)


def test_unknown_raises():
    with pytest.raises(ValueError):
        build_report(detect("!!!"))
