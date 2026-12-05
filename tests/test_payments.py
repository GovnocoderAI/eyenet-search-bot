import random
import re

from app.services import payments


def test_stars_invoice():
    invoice = payments.build_invoice("c10", "stars")
    assert invoice["method"] == "stars"
    assert invoice["address"] is None
    assert invoice["amount"] == str(payments.PRODUCTS["c10"]["stars"])


def test_btc_address_format():
    invoice = payments.build_invoice("p1", "btc")
    assert re.fullmatch(r"bc1q[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}", invoice["address"])


def test_eth_address_format():
    invoice = payments.build_invoice("p1", "eth")
    assert re.fullmatch(r"0x[0-9a-f]{40}", invoice["address"])


def test_trx_address_format():
    invoice = payments.build_invoice("p7", "trx")
    assert invoice["address"].startswith("T")
    assert len(invoice["address"]) == 34
    assert invoice["memo"] is not None


def test_ton_address_format():
    invoice = payments.build_invoice("pf", "ton")
    assert invoice["address"].startswith("UQ")
    assert len(invoice["address"]) == 48


def test_roll_outcome():
    assert payments.roll_outcome(1.0, 0.0, random.Random(1)) == "success"
    assert payments.roll_outcome(0.0, 1.0, random.Random(1)) == "failed"
    assert payments.roll_outcome(0.0, 0.0, random.Random(1)) == "pending"


def test_effective_success_chance_grows_and_guarantees():
    base = 0.10
    low = payments.effective_success_chance(base, 0, 1)
    mid = payments.effective_success_chance(base, 90, 1)
    high = payments.effective_success_chance(base, payments.RAMP_SECONDS, 1)
    assert low < mid < high
    assert high == 1.0


def test_attempts_increase_chance():
    base = 0.10
    assert payments.effective_success_chance(base, 0, 1) < payments.effective_success_chance(
        base, 0, 5
    )


def test_fail_only_early():
    assert payments.effective_fail_chance(0.25, 0) == 0.25
    assert payments.effective_fail_chance(0.25, 60) == 0.0


def test_reward_for():
    assert payments.reward_for("c30") == {"credits": 30}
    assert payments.reward_for("p7") == {"premium_days": 7}
    assert payments.reward_for("pf") == {"premium_days": -1}
