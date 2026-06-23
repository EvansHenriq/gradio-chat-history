"""Persistência de conversas em SQLite (histórico do chat).

Duas tabelas simples: `conversations` e `messages`. Sem ORM — sqlite3 da stdlib.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "chat_history.sqlite"


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def init_db() -> None:
    with _conn() as c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS conversations (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        c.execute(
            """CREATE TABLE IF NOT EXISTS messages (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL REFERENCES conversations(id),
                role            TEXT NOT NULL,
                content         TEXT NOT NULL,
                created_at      TEXT NOT NULL
            )"""
        )


def create_conversation(title: str) -> int:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO conversations (title, created_at) VALUES (?, ?)",
            (title or "Nova conversa", _now()),
        )
        return int(cur.lastrowid)


def list_conversations() -> list[dict]:
    with _conn() as c:
        rows = c.execute(
            "SELECT id, title, created_at FROM conversations ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def get_messages(conversation_id: int) -> list[dict]:
    with _conn() as c:
        rows = c.execute(
            "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
            (conversation_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def add_message(conversation_id: int, role: str, content: str) -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO messages (conversation_id, role, content, created_at) "
            "VALUES (?, ?, ?, ?)",
            (conversation_id, role, content, _now()),
        )


if __name__ == "__main__":
    # Teste rápido da camada de dados.
    init_db()
    cid = create_conversation("Conversa de teste")
    add_message(cid, "user", "Olá")
    add_message(cid, "assistant", "Oi! Como posso ajudar?")
    print("Conversas:", list_conversations())
    print("Mensagens:", get_messages(cid))
