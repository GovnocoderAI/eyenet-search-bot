import pytest

from app.services.detector import QueryType, detect, detect_link


@pytest.mark.parametrize(
    "value",
    ["+7 999 123-45-67", "89991234567", "9991234567", "+79991234567", "8 (999) 123-45-67"],
)
def test_phone_formats(value):
    result = detect(value)
    assert result.kind is QueryType.PHONE
    assert result.normalized == "+79991234567"


def test_email():
    result = detect("Ivan.Petrov@mail.ru")
    assert result.kind is QueryType.EMAIL
    assert result.normalized == "ivan.petrov@mail.ru"


def test_username():
    result = detect("@some_user")
    assert result.kind is QueryType.USERNAME
    assert result.normalized == "some_user"


def test_cyrillic_nick():
    result = detect("Виталий")
    assert result.kind is QueryType.USERNAME
    assert result.normalized == "виталий"


def test_full_name():
    result = detect("Иванов Иван Иванович")
    assert result.kind is QueryType.NAME


def test_plate():
    result = detect("А123ВС77")
    assert result.kind is QueryType.PLATE
    assert result.normalized == "А123ВС77"


def test_ipv4():
    result = detect("95.24.10.7")
    assert result.kind is QueryType.IPV4


@pytest.mark.parametrize(
    "value", ["https://example.com/path", "www.example.com", "t.me/durov", "vk.com/id1"]
)
def test_url(value):
    assert detect(value).kind is QueryType.URL


def test_detect_link_bare_domain():
    result = detect_link("example.com")
    assert result.kind is QueryType.URL
    assert result.normalized == "https://example.com"


def test_detect_link_invalid():
    assert detect_link("not a link").kind is QueryType.UNKNOWN


@pytest.mark.parametrize("value", ["", "   ", "!!!", "999", "9999999999999999", "1.2.3"])
def test_unknown(value):
    assert detect(value).kind is QueryType.UNKNOWN
