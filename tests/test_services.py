import re

from app.services.detector import detect, detect_link
from app.services.deanon import build_deanon
from app.services.fileanalysis import build_file_report, extract_entities
from app.services.linksearch import build_link
from app.services.photo import build_photo
from app.services.render import render_report

SAMPLE = """
Иван Петров, тел +7 999 123-45-67, почта ivan.petrov@mail.ru,
сайт https://example.com, ip 95.24.10.7, ник @some_user,
авто А123ВС77, карта 4276 1234 5678 9010
"""


def test_deanon_deterministic():
    first = build_deanon("@some_user")
    second = build_deanon("@some_user")
    assert first.payload == second.payload
    text = render_report("#RPT-1", first.payload)
    assert "🔒" in text


def test_link_deterministic():
    detection = detect_link("example.com")
    assert build_link(detection).payload == build_link(detection).payload


def test_photo_deterministic():
    first = build_photo("file-1", 1000, 800, 600)
    second = build_photo("file-1", 1000, 800, 600)
    assert first.payload == second.payload
    assert build_photo("file-2", 1000, 800, 600).payload != first.payload


def test_extract_entities():
    entities = extract_entities(SAMPLE)
    assert entities["phone"] == ["+79991234567"]
    assert entities["email"] == ["ivan.petrov@mail.ru"]
    assert "https://example.com" in entities["url"]
    assert "95.24.10.7" in entities["ipv4"]
    assert "some_user" in entities["username"]
    assert "А123ВС77" in entities["plate"]
    assert any(card.endswith("9010") for card in entities["card"])


def test_file_report_uses_content():
    report = build_file_report("leaks.txt", len(SAMPLE), SAMPLE)
    assert report.payload["total"] == sum(
        len(values) for values in extract_entities(SAMPLE).values()
    )
    text = render_report("#RPT-1", report.payload)
    assert "📄" in text
    assert "Найдено сущностей" in text


def test_file_report_empty():
    report = build_file_report("empty.txt", 0, "")
    assert report.payload["total"] == 0
    assert report.total_found == 0
