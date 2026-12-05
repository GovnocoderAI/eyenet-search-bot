"""Слой хранения: SQLite, лимиты, отчёты, счета, кредиты, Premium, рефералы."""
from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

MSK = timezone(timedelta(hours=3))
FOREVER = "9999-12-31T23:59:59+03:00"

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
CREATE TABLE IF NOT EXISTS reports (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    seq        INTEGER NOT NULL,
    report_id  TEXT    NOT NULL,
    kind       TEXT    NOT NULL,
    preview    TEXT    NOT NULL,
    payload    TEXT    NOT NULL,
    revealed   INTEGER NOT NULL DEFAULT 0,
    risk       INTEGER NOT NULL DEFAULT 0,
    confidence INTEGER NOT NULL DEFAULT 0,
    total      INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL
);
CREATE TABLE IF NOT EXISTS invoices (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    seq        INTEGER NOT NULL,
    user_id    INTEGER NOT NULL,
    item_id    TEXT    NOT NULL,
    item_title TEXT    NOT NULL,
    method     TEXT    NOT NULL,
    coin       TEXT,
    amount     TEXT,
    address    TEXT,
    memo       TEXT,
    status     TEXT    NOT NULL,
    attempts   INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL
);
"""

_USER_ADDITIONS = {
    "credits": "INTEGER NOT NULL DEFAULT 0",
    "premium_until": "TEXT",
    "referrer_id": "INTEGER",
    "referred_count": "INTEGER NOT NULL DEFAULT 0",
}
_INVOICE_ADDITIONS = {
    "attempts": "INTEGER NOT NULL DEFAULT 0",
}


def msk_now() -> datetime:
    return datetime.now(MSK)


def now_iso() -> str:
    return msk_now().isoformat(timespec="seconds")


def today_str() -> str:
    return msk_now().date().isoformat()


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=MSK)
    return dt


def seconds_until_reset() -> int:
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
                self._ensure_columns(conn, "users", _USER_ADDITIONS)
                self._ensure_columns(conn, "invoices", _INVOICE_ADDITIONS)
                conn.commit()
            finally:
                conn.close()

    @staticmethod
    def _ensure_columns(
        conn: sqlite3.Connection, table: str, additions: dict[str, str]
    ) -> None:
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
        for name, decl in additions.items():
            if name not in columns:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {decl}")

    # ----------------------------------------------------------- users

    def _sync_user(self, conn: sqlite3.Connection, user_id: int) -> sqlite3.Row:
        today = today_str()
        conn.execute(
            "INSERT OR IGNORE INTO users(user_id, first_seen, requests_today, reset_date) "
            "VALUES (?, ?, 0, ?)",
            (user_id, now_iso(), today),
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

    def get_profile(self, user_id: int) -> dict:
        with self._lock:
            conn = self._connect()
            try:
                row = self._sync_user(conn, user_id)
                conn.commit()
                premium_until = row["premium_until"]
                premium = bool(parse_dt(premium_until) and parse_dt(premium_until) > msk_now())
                return {
                    "user_id": int(row["user_id"]),
                    "first_seen": str(row["first_seen"]),
                    "requests_today": int(row["requests_today"]),
                    "credits": int(row["credits"] or 0),
                    "premium_until": premium_until,
                    "premium": premium,
                    "referrer_id": row["referrer_id"],
                    "referred_count": int(row["referred_count"] or 0),
                }
            finally:
                conn.close()

    def is_premium(self, user_id: int) -> bool:
        return bool(self.get_profile(user_id)["premium"])

    def set_premium_days(self, user_id: int, days: int) -> str:
        with self._lock:
            conn = self._connect()
            try:
                row = self._sync_user(conn, user_id)
                if days < 0:
                    until = FOREVER
                else:
                    current = parse_dt(row["premium_until"])
                    base = current if current and current > msk_now() else msk_now()
                    until = (base + timedelta(days=days)).isoformat(timespec="seconds")
                conn.execute("UPDATE users SET premium_until=? WHERE user_id=?", (until, user_id))
                conn.commit()
                return until
            finally:
                conn.close()

    def add_credits(self, user_id: int, amount: int) -> int:
        with self._lock:
            conn = self._connect()
            try:
                self._sync_user(conn, user_id)
                conn.execute(
                    "UPDATE users SET credits=credits+? WHERE user_id=?", (amount, user_id)
                )
                conn.commit()
                row = conn.execute(
                    "SELECT credits FROM users WHERE user_id=?", (user_id,)
                ).fetchone()
                return int(row["credits"])
            finally:
                conn.close()

    def spend_credits(self, user_id: int, amount: int) -> bool:
        with self._lock:
            conn = self._connect()
            try:
                self._sync_user(conn, user_id)
                row = conn.execute(
                    "SELECT credits FROM users WHERE user_id=?", (user_id,)
                ).fetchone()
                if int(row["credits"]) < amount:
                    return False
                conn.execute(
                    "UPDATE users SET credits=credits-? WHERE user_id=?", (amount, user_id)
                )
                conn.commit()
                return True
            finally:
                conn.close()

    # ----------------------------------------------------------- counters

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

    # ----------------------------------------------------------- reports

    def create_report(
        self,
        user_id: int,
        kind: str,
        preview: str,
        payload_json: str,
        risk: int,
        confidence: int,
        total: int,
        checksum: str,
    ) -> tuple[int, str]:
        with self._lock:
            conn = self._connect()
            try:
                self._bump(conn, "report_seq", 1)
                seq = int(
                    conn.execute(
                        "SELECT value FROM counters WHERE key='report_seq'"
                    ).fetchone()["value"]
                )
                report_id = f"#RPT-{seq:06d}-{checksum}"
                conn.execute(
                    "INSERT INTO reports(user_id, seq, report_id, kind, preview, payload, "
                    "revealed, risk, confidence, total, created_at) "
                    "VALUES (?,?,?,?,?,?,0,?,?,?,?)",
                    (
                        user_id,
                        seq,
                        report_id,
                        kind,
                        preview,
                        payload_json,
                        risk,
                        confidence,
                        total,
                        now_iso(),
                    ),
                )
                conn.commit()
                return seq, report_id
            finally:
                conn.close()

    def list_reports(self, user_id: int, limit: int = 20) -> list[dict]:
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT seq, report_id, kind, preview, revealed, risk, confidence, "
                    "total, created_at FROM reports WHERE user_id=? "
                    "ORDER BY seq DESC LIMIT ?",
                    (user_id, limit),
                ).fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()

    def get_report(self, user_id: int, seq: int) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM reports WHERE user_id=? AND seq=?", (user_id, seq)
                ).fetchone()
                return dict(row) if row else None
            finally:
                conn.close()

    def set_report_revealed(self, user_id: int, seq: int) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE reports SET revealed=1 WHERE user_id=? AND seq=?",
                    (user_id, seq),
                )
                conn.commit()
            finally:
                conn.close()

    # ----------------------------------------------------------- invoices

    def create_invoice(self, user_id: int, data: dict) -> int:
        with self._lock:
            conn = self._connect()
            try:
                self._bump(conn, "invoice_seq", 1)
                seq = int(
                    conn.execute(
                        "SELECT value FROM counters WHERE key='invoice_seq'"
                    ).fetchone()["value"]
                )
                stamp = now_iso()
                conn.execute(
                    "INSERT INTO invoices(seq, user_id, item_id, item_title, method, coin, "
                    "amount, address, memo, status, created_at, updated_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        seq,
                        user_id,
                        data["item_id"],
                        data["item_title"],
                        data["method"],
                        data.get("coin"),
                        data.get("amount"),
                        data.get("address"),
                        data.get("memo"),
                        data.get("status", "pending"),
                        stamp,
                        stamp,
                    ),
                )
                self._bump(conn, "invoices_created", 1)
                conn.commit()
                return seq
            finally:
                conn.close()

    def get_invoice(self, seq: int) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute("SELECT * FROM invoices WHERE seq=?", (seq,)).fetchone()
                return dict(row) if row else None
            finally:
                conn.close()

    def update_invoice_status(self, seq: int, status: str) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE invoices SET status=?, updated_at=? WHERE seq=?",
                    (status, now_iso(), seq),
                )
                conn.commit()
            finally:
                conn.close()

    def bump_invoice_attempt(self, seq: int) -> int:
        """Увеличивает счётчик проверок и возвращает новое значение."""
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE invoices SET attempts=attempts+1, updated_at=? WHERE seq=?",
                    (now_iso(), seq),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT attempts FROM invoices WHERE seq=?", (seq,)
                ).fetchone()
                return int(row["attempts"]) if row else 0
            finally:
                conn.close()

    def list_invoices(self, user_id: int, limit: int = 10) -> list[dict]:
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT seq, item_title, method, coin, amount, status, created_at "
                    "FROM invoices WHERE user_id=? ORDER BY seq DESC LIMIT ?",
                    (user_id, limit),
                ).fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()

    # ----------------------------------------------------------- referrals

    def add_referral(self, referrer_id: int, new_user_id: int) -> bool:
        if referrer_id == new_user_id:
            return False
        with self._lock:
            conn = self._connect()
            try:
                row = self._sync_user(conn, new_user_id)
                if row["referrer_id"] is not None:
                    return False
                conn.execute(
                    "UPDATE users SET referrer_id=? WHERE user_id=?",
                    (referrer_id, new_user_id),
                )
                self._sync_user(conn, referrer_id)
                conn.execute(
                    "UPDATE users SET referred_count=referred_count+1 WHERE user_id=?",
                    (referrer_id,),
                )
                conn.commit()
                return True
            finally:
                conn.close()

    # ----------------------------------------------------------- stats

    def get_stats(self) -> dict[str, int]:
        with self._lock:
            conn = self._connect()
            try:
                users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
                reports = conn.execute("SELECT COUNT(*) AS c FROM reports").fetchone()["c"]
                invoices = conn.execute("SELECT COUNT(*) AS c FROM invoices").fetchone()["c"]

                def counter(key: str) -> int:
                    row = conn.execute(
                        "SELECT value FROM counters WHERE key=?", (key,)
                    ).fetchone()
                    return int(row["value"]) if row else 0

                premium_row = conn.execute(
                    "SELECT COUNT(*) AS c FROM users WHERE premium_until IS NOT NULL "
                    "AND premium_until > ?",
                    (now_iso(),),
                ).fetchone()
                return {
                    "users": int(users),
                    "total_requests": counter("total_requests"),
                    "premium_clicks": counter("premium_clicks"),
                    "reports": int(reports),
                    "invoices": int(invoices),
                    "payments_success": counter("payments_success"),
                    "active_premium": int(premium_row["c"]),
                }
            finally:
                conn.close()
