"""Имитация платежей: товары, крипто-адреса и счета.

Реальных платежей нет: Stars/кошельки только отображаются.
"""
from __future__ import annotations

import random

PRODUCTS: dict[str, dict] = {
    "c10": {"title": "10 кредитов", "rub": 149, "stars": 75, "credits": 10},
    "c30": {"title": "30 кредитов", "rub": 349, "stars": 190, "credits": 30},
    "c100": {"title": "100 кредитов", "rub": 990, "stars": 550, "credits": 100},
    "p1": {"title": "Premium · 1 день", "rub": 149, "stars": 90, "premium_days": 1},
    "p7": {"title": "Premium · 7 дней", "rub": 490, "stars": 290, "premium_days": 7},
    "pf": {"title": "Premium · навсегда", "rub": 1990, "stars": 1200, "premium_days": -1},
}

COINS: dict[str, dict] = {
    "btc": {"name": "BTC", "network": "Bitcoin", "rate": 6_500_000, "memo": False, "decimals": 8},
    "eth": {"name": "ETH", "network": "Ethereum (ERC-20)", "rate": 280_000, "memo": False, "decimals": 6},
    "trx": {"name": "TRX", "network": "Tron (TRC-20)", "rate": 18, "memo": True, "decimals": 3},
    "ton": {"name": "TON", "network": "The Open Network", "rate": 450, "memo": True, "decimals": 4},
}

METHOD_ORDER = ["stars", "btc", "eth", "trx", "ton"]
METHOD_LABELS = {
    "stars": "⭐ Telegram Stars",
    "btc": "₿ BTC",
    "eth": "Ξ ETH",
    "trx": "⟠ TRX",
    "ton": "💎 TON",
}

_BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
_BASE58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_TON_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
_HEX = "0123456789abcdef"


def _btc_address(rng: random.Random) -> str:
    return "bc1q" + "".join(rng.choice(_BECH32) for _ in range(38))


def _eth_address(rng: random.Random) -> str:
    return "0x" + "".join(rng.choice(_HEX) for _ in range(40))


def _trx_address(rng: random.Random) -> str:
    return "T" + "".join(rng.choice(_BASE58) for _ in range(33))


def _ton_address(rng: random.Random) -> str:
    return "UQ" + "".join(rng.choice(_TON_CHARS) for _ in range(46))


_ADDRESS_BUILDERS = {
    "btc": _btc_address,
    "eth": _eth_address,
    "trx": _trx_address,
    "ton": _ton_address,
}


def coin_amount(rub: int, coin: str) -> str:
    info = COINS[coin]
    amount = rub / info["rate"]
    return f"{amount:.{info['decimals']}f}".rstrip("0").rstrip(".")


def coin_fee(coin: str) -> str:
    info = COINS[coin]
    fee = 75 / info["rate"]
    return f"{fee:.{info['decimals']}f}".rstrip("0").rstrip(".")


def build_invoice(product_id: str, method: str, rng: random.Random | None = None) -> dict:
    product = PRODUCTS[product_id]
    r = rng or random.Random()

    if method == "stars":
        return {
            "item_id": product_id,
            "item_title": product["title"],
            "method": "stars",
            "coin": "stars",
            "coin_name": "Telegram Stars",
            "network": "Telegram Stars",
            "amount": str(product["stars"]),
            "address": None,
            "memo": None,
            "fee": "0",
            "rub": product["rub"],
            "status": "pending",
        }

    info = COINS[method]
    return {
        "item_id": product_id,
        "item_title": product["title"],
        "method": method,
        "coin": method,
        "coin_name": info["name"],
        "network": info["network"],
        "amount": coin_amount(product["rub"], method),
        "address": _ADDRESS_BUILDERS[method](r),
        "memo": str(r.randint(100000, 9999999)) if info["memo"] else None,
        "fee": coin_fee(method),
        "rub": product["rub"],
        "status": "pending",
    }


GRACE_SECONDS = 20
RAMP_SECONDS = 180


def effective_success_chance(
    base_chance: float, elapsed_seconds: float, attempts: int = 0
) -> float:
    """Шанс успеха растёт со временем и числом проверок (дозревание счёта)."""
    base = max(0.0, min(1.0, base_chance))
    attempts_bonus = min(0.25, 0.05 * max(0, attempts - 1))
    if elapsed_seconds >= RAMP_SECONDS:
        return 1.0
    if elapsed_seconds <= GRACE_SECONDS:
        return min(0.95, base + attempts_bonus)
    progress = (elapsed_seconds - GRACE_SECONDS) / (RAMP_SECONDS - GRACE_SECONDS)
    return min(1.0, base + progress * (1.0 - base) + attempts_bonus)


def effective_fail_chance(fail_chance: float, elapsed_seconds: float) -> float:
    """Отказы возможны только в самом начале; дальше — ожидание или успех."""
    if elapsed_seconds >= GRACE_SECONDS:
        return 0.0
    return max(0.0, min(1.0, fail_chance))


def roll_outcome(success_chance: float, fail_chance: float, rng: random.Random | None = None) -> str:
    r = rng or random.Random()
    success_chance = max(0.0, min(1.0, success_chance))
    fail_chance = max(0.0, min(1.0 - success_chance, fail_chance))
    roll = r.random()
    if roll < success_chance:
        return "success"
    if roll < success_chance + fail_chance:
        return "failed"
    return "pending"


def reward_for(product_id: str) -> dict:
    """Возвращает {'credits': n} или {'premium_days': n}."""
    product = PRODUCTS[product_id]
    if "credits" in product:
        return {"credits": product["credits"]}
    return {"premium_days": product["premium_days"]}
