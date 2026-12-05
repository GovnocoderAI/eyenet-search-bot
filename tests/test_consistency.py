"""Проверки согласованности: все поля отчёта относятся к одной персоне."""
from __future__ import annotations

import re

from app.services.deanon import build_deanon
from app.services.detector import detect, detect_link
from app.services.fileanalysis import build_file_report
from app.services.generator import build_report
from app.services.linksearch import build_link
from app.services.persona import (
    mask_address_str,
    mask_card_str,
    mask_email_str,
    mask_gps_str,
    mask_name_str,
    mask_passport_str,
    mask_phone_str,
    mask_snils_str,
    mask_vin_str,
)
from app.services.photo import build_photo

MASKERS = {
    "Паспорт": mask_passport_str,
    "СНИЛС": mask_snils_str,
    "Адрес": mask_address_str,
    "Карта": mask_card_str,
    "Телефон": mask_phone_str,
    "Email": mask_email_str,
    "Владелец": mask_name_str,
    "ФИО": mask_name_str,
    "VIN": mask_vin_str,
    "Точный адрес": mask_address_str,
    "GPS": mask_gps_str,
    "Контакты админа": mask_email_str,
    "Владелец домена": mask_name_str,
    "Имя": mask_name_str,
}

NAME_LABELS = ("ФИО", "Владелец", "Владелец домена", "Имя")


def _digits(value: str) -> str:
    return re.sub(r"\D", "", value)


def _all_reports():
    for query in [
        "+79991234567",
        "ivan.petrov@mail.ru",
        "@some_user",
        "Иванов Иван Иванович",
        "А123ВС77",
        "95.24.10.7",
        "https://example.com",
    ]:
        yield build_report(detect(query))
    yield build_deanon("@some_user")
    yield build_deanon("+7 999 123-45-67")
    yield build_link(detect_link("example.com"))
    yield build_photo("uid", 1000, 800, 600)
    yield build_file_report("x.txt", 120, "Иван Петров +7 999 123-45-67 ivan@mail.ru")


def test_masks_match_full_values():
    for report in _all_reports():
        for field in report.payload.get("locked") or []:
            masker = MASKERS.get(field["label"])
            if masker is None:
                continue
            assert field["masked"] == masker(field["full"]), field["label"]


def test_phone_anchor():
    report = build_report(detect("+7 999 123-45-67"))
    assert _digits(report.payload["identity"]["phone"]) == "79991234567"


def test_email_anchor():
    report = build_report(detect("Ivan.Petrov@mail.ru"))
    assert report.payload["identity"]["email"] == "ivan.petrov@mail.ru"


def test_username_anchor():
    report = build_report(detect("@some_user"))
    assert report.payload["identity"]["username"] == "some_user"


def test_name_anchor():
    report = build_report(detect("Иванов Иван Иванович"))
    assert report.payload["identity"]["name"].lower() == "иванов иван иванович"


def test_deanon_person_consistent():
    report = build_deanon("@some_user")
    identity = report.payload["identity"]

    person_line = next(
        line for line in report.payload["open"] if "Предполагаемое лицо" in line
    )
    assert mask_name_str(identity["name"]) in person_line

    name_locked = next(f for f in report.payload["locked"] if f["label"] == "ФИО")
    assert name_locked["full"] == identity["name"]

    aliases_line = next(line for line in report.payload["open"] if "Алиасы" in line)
    for handle in identity["handles"][:2]:
        assert handle in aliases_line


def test_deanon_phone_anchor():
    report = build_deanon("+7 999 123-45-67")
    assert _digits(report.payload["identity"]["phone"]) == "79991234567"


def test_username_handles_derived_from_nick():
    report = build_report(detect("@some_user"))
    identity = report.payload["identity"]
    base = "some_user"
    assert identity["username"] == base
    assert identity["handles"][0] == base
    for handle in identity["handles"]:
        normalized = handle.replace(".", "_")
        assert (
            normalized == base
            or normalized.startswith(base)
            or normalized.startswith("the_" + base)
        )


def test_related_identifiers_from_persona():
    report = build_report(detect("+79991234567"))
    identity = report.payload["identity"]
    joined = " ".join(report.payload.get("similar") or [])
    assert identity["handles"][0] in joined
    assert mask_email_str(identity["email"]) in joined


def test_single_name_identity_per_report():
    for report in _all_reports():
        identity = report.payload["identity"]
        for field in report.payload.get("locked") or []:
            if field["label"] in NAME_LABELS:
                assert field["full"] == identity["name"]
