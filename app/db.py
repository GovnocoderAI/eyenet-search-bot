"""Слой хранения: SQLite, счётчики и суточные лимиты (сброс в 00:00 МСК)."""
from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

MSK = timezone(timedelta(hours=3))

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id        INTEGER PRIMARY KEY,
    first_seen     TEXT    NOT NULL,
    requests_today INTEGER NOT NULL DEFAULT 0,
    reset_date     TEXT    NOT NULL
);
CREATE TABLE IF NOT EXISTS counters (
    key   TEXT    PRIMARY KEY,
    value INTEGER NOT NULL DEFAULT 0
);
"""


def msk_now() -> datetime:
    return datetime.now(MSK)


def today_str() -> str:
    return msk_now().date().isoformat()


def seconds_until_reset() -> int:
    """Секунды до ближайшей полуночи по Москве."""
    now = msk_now()
    tomorrow = (now + timedelta(days=1)).date()
    midnight = datetime.combine(tomorrow, datetime.min.time(), tzinfo=MSK)
    return max(0, int((midnight - now).total_seconds()))


def format_until_reset(seconds: int) -> str:
    hours, remainder = divmod(max(0, seconds), 3600)
    minutes = remainder // 60
    if hours:
        return f"{hours} ч {minutes} мин"
    return f"{minutes} мин"


class Database:
    """Небольшая потокобезопасная обёртка над SQLite."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.executescript(SCHEMA)
                conn.commit()
            finally:
                conn.close()

    def _sync_user(self, conn: sqlite3.Connection, user_id: int) -> sqlite3.Row:
        today = today_str()
        conn.execute(
            "INSERT OR IGNORE INTO users(user_id, first_seen, requests_today, reset_date) "
            "VALUES (?, ?, 0, ?)",
            (user_id, msk_now().isoformat(timespec="seconds"), today),
        )
        row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        if row["reset_date"] != today:
            conn.execute(
                "UPDATE users SET requests_today=0, reset_date=? WHERE user_id=?",
                (today, user_id),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        return row

    def register_user(self, user_id: int) -> None:
        with self._lock:
            conn = self._connect()
            try:
                self._sync_user(conn, user_id)
                conn.commit()
            finally:
                conn.close()

    def get_usage(self, user_id: int) -> tuple[int, str]:
        """Возвращает (запросов сегодня, дата первого входа)."""
        with self._lock:
            conn = self._connect()
            try:
                row = self._sync_user(conn, user_id)
                conn.commit()
                return int(row["requests_today"]), str(row["first_seen"])
            finally:
                conn.close()

    def consume_request(self, user_id: int) -> int:
        with self._lock:
            conn = self._connect()
            try:
                self._sync_user(conn, user_id)
                conn.execute(
                    "UPDATE users SET requests_today=requests_today+1 WHERE user_id=?",
                    (user_id,),
                )
                self._bump(conn, "total_requests", 1)
                conn.commit()
                row = conn.execute(
                    "SELECT requests_today FROM users WHERE user_id=?", (user_id,)
                ).fetchone()
                return int(row["requests_today"])
            finally:
                conn.close()

    @staticmethod
    def _bump(conn: sqlite3.Connection, key: str, amount: int = 1) -> None:
        conn.execute("INSERT OR IGNORE INTO counters(key, value) VALUES(?, 0)", (key,))
        conn.execute("UPDATE counters SET value=value+? WHERE key=?", (amount, key))

    def increment_counter(self, key: str, amount: int = 1) -> None:
        with self._lock:
            conn = self._connect()
            try:
                self._bump(conn, key, amount)
                conn.commit()
            finally:
                conn.close()

    def get_counter(self, key: str) -> int:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute("SELECT value FROM counters WHERE key=?", (key,)).fetchone()
                return int(row["value"]) if row else 0
            finally:
                conn.close()

    def get_stats(self) -> dict[str, int]:
        with self._lock:
            conn = self._connect()
            try:
                users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
                total = conn.execute(
                    "SELECT value FROM counters WHERE key='total_requests'"
                ).fetchone()
                premium = conn.execute(
                    "SELECT value FROM counters WHERE key='premium_clicks'"
                ).fetchone()
                return {
                    "users": int(users),
                    "total_requests": int(total["value"]) if total else 0,
                    "premium_clicks": int(premium["value"]) if premium else 0,
                }
            finally:
                conn.close()
