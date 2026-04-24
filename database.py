"""
database.py — SQLite база данных для LolzLoader Support Bot
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "support.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            full_name   TEXT,
            language    TEXT DEFAULT 'ru',
            created_at  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS tickets (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            category    TEXT NOT NULL,
            priority    TEXT NOT NULL DEFAULT 'medium',
            status      TEXT NOT NULL DEFAULT 'open',
            created_at  TEXT DEFAULT (datetime('now')),
            closed_at   TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id   INTEGER NOT NULL,
            sender      TEXT NOT NULL,
            text        TEXT,
            sent_at     TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        );
        """)


# ── Users ─────────────────────────────────────────────────────────────────

def upsert_user(user_id: int, username: str, full_name: str):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO users (user_id, username, full_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username  = excluded.username,
                full_name = excluded.full_name
        """, (user_id, username or "", full_name or ""))


def get_user(user_id: int) -> sqlite3.Row | None:
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()


def set_user_language(user_id: int, lang: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE users SET language = ? WHERE user_id = ?", (lang, user_id)
        )


def get_user_language(user_id: int) -> str:
    row = get_user(user_id)
    return row["language"] if row else "ru"


# ── Tickets ───────────────────────────────────────────────────────────────

def create_ticket(user_id: int, category: str, priority: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tickets (user_id, category, priority) VALUES (?, ?, ?)",
            (user_id, category, priority)
        )
        return cur.lastrowid


def get_ticket(ticket_id: int) -> sqlite3.Row | None:
    with get_conn() as conn:
        return conn.execute(
            """SELECT t.*, u.username, u.full_name, u.language
               FROM tickets t JOIN users u ON t.user_id = u.user_id
               WHERE t.id = ?""",
            (ticket_id,)
        ).fetchone()


def get_open_ticket_by_user(user_id: int) -> sqlite3.Row | None:
    with get_conn() as conn:
        return conn.execute(
            """SELECT t.*, u.username, u.full_name, u.language
               FROM tickets t JOIN users u ON t.user_id = u.user_id
               WHERE t.user_id = ? AND t.status = 'open'
               ORDER BY t.id DESC LIMIT 1""",
            (user_id,)
        ).fetchone()


def close_ticket(ticket_id: int):
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET status = 'closed', closed_at = datetime('now') WHERE id = ?",
            (ticket_id,)
        )


def reopen_ticket(ticket_id: int):
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET status = 'open', closed_at = NULL WHERE id = ?",
            (ticket_id,)
        )


def set_ticket_priority(ticket_id: int, priority: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET priority = ? WHERE id = ?",
            (priority, ticket_id)
        )


def get_open_tickets() -> list[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            """SELECT t.*, u.username, u.full_name
               FROM tickets t JOIN users u ON t.user_id = u.user_id
               WHERE t.status = 'open'
               ORDER BY
                 CASE t.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 WHEN 'low' THEN 3 END,
                 t.created_at ASC"""
        ).fetchall()


def get_all_tickets(limit: int = 15) -> list[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            """SELECT t.*, u.username, u.full_name
               FROM tickets t JOIN users u ON t.user_id = u.user_id
               ORDER BY t.id DESC LIMIT ?""",
            (limit,)
        ).fetchall()


# ── Messages ──────────────────────────────────────────────────────────────

def add_message(ticket_id: int, sender: str, text: str):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO messages (ticket_id, sender, text) VALUES (?, ?, ?)",
            (ticket_id, sender, text)
        )


def get_messages(ticket_id: int, limit: int = 10) -> list[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            """SELECT * FROM messages
               WHERE ticket_id = ?
               ORDER BY id DESC LIMIT ?""",
            (ticket_id, limit)
        ).fetchall()[::-1]


def count_messages(ticket_id: int) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) as cnt FROM messages WHERE ticket_id = ?",
            (ticket_id,)
        ).fetchone()
        return row["cnt"] if row else 0
