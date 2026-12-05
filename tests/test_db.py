from app.db import Database


def test_migration_idempotent(tmp_path):
    path = tmp_path / "test.db"
    first = Database(path)
    Database(path)  # повторная инициализация не должна падать
    profile = first.get_profile(1)
    assert profile["credits"] == 0
    assert profile["premium"] is False


def test_credits_and_premium(tmp_path):
    db = Database(tmp_path / "test.db")
    db.register_user(1)
    assert db.add_credits(1, 5) == 5
    assert db.spend_credits(1, 3) is True
    assert db.get_profile(1)["credits"] == 2
    assert db.spend_credits(1, 99) is False
    db.set_premium_days(1, 1)
    assert db.is_premium(1) is True


def test_referrals(tmp_path):
    db = Database(tmp_path / "test.db")
    db.register_user(10)
    db.register_user(20)
    assert db.add_referral(10, 20) is True
    assert db.add_referral(10, 20) is False
    assert db.get_profile(10)["referred_count"] == 1
    assert db.add_referral(20, 20) is False


def test_report_sequence(tmp_path):
    db = Database(tmp_path / "test.db")
    db.register_user(1)
    seq1, id1 = db.create_report(1, "phone", "preview", "{}", 50, 90, 10, "ABCDEF")
    seq2, id2 = db.create_report(1, "phone", "preview", "{}", 50, 90, 10, "ABCDEF")
    assert (seq1, seq2) == (1, 2)
    assert id1 == "#RPT-000001-ABCDEF"
    assert db.get_report(1, 1)["report_id"] == id1
    assert len(db.list_reports(1)) == 2


def test_invoice_sequence(tmp_path):
    db = Database(tmp_path / "test.db")
    db.register_user(1)
    data = {
        "item_id": "c10",
        "item_title": "10 кредитов",
        "method": "stars",
        "coin": "stars",
        "amount": "75",
        "address": None,
        "memo": None,
        "status": "pending",
    }
    assert db.create_invoice(1, data) == 1
    assert db.create_invoice(1, data) == 2
    assert db.get_invoice(1)["status"] == "pending"
    db.update_invoice_status(1, "success")
    assert db.get_invoice(1)["status"] == "success"


def test_invoice_attempts(tmp_path):
    db = Database(tmp_path / "test.db")
    db.register_user(1)
    data = {
        "item_id": "c10",
        "item_title": "10 кредитов",
        "method": "stars",
        "coin": "stars",
        "amount": "75",
        "address": None,
        "memo": None,
        "status": "pending",
    }
    seq = db.create_invoice(1, data)
    assert db.bump_invoice_attempt(seq) == 1
    assert db.bump_invoice_attempt(seq) == 2
    assert db.get_invoice(seq)["attempts"] == 2
