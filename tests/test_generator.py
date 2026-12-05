import re

import pytest

from app.services.detector import detect
from app.services.generator import generate_report


def test_deterministic_same_query():
    detection = detect("+79991234567")
    first = generate_report(detection)
    second = generate_report(detection)
    assert first.text == second.text
    assert first.report_id == second.report_id
    assert first.total_found == second.total_found


@pytest.mark.parametrize(
    "value",
    ["+79991234567", "ivan.petrov@mail.ru", "@some_user", "Иванов Иван", "А123ВС77", "95.24.10.7"],
)
def test_deterministic_all_types(value):
    detection = detect(value)
    assert generate_report(detection).text == generate_report(detection).text


def test_different_queries_differ():
    first = generate_report(detect("+79991234567"))
    second = generate_report(detect("+79997654321"))
    assert first.text != second.text


def test_report_contains_masks_and_premium():
    report = generate_report(detect("+79991234567"))
    assert "🔒" in report.text
    assert "Premium" in report.text
    assert report.report_id.startswith("#RPT-")


def test_no_raw_card_number():
    for value in ["+79991234567", "ivan.petrov@mail.ru", "Иванов Иван Иванович"]:
        text = generate_report(detect(value)).text
        assert not re.search(r"\b\d{4} \d{4} \d{4} \d{4}\b", text)


def test_unknown_raises():
    with pytest.raises(ValueError):
        generate_report(detect("!!!"))
