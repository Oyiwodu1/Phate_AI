"""Database storage for Echo conversations (PostgreSQL in production, SQLite locally)."""

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL")
DATA_DIR = Path(os.getenv("ECHO_DATA_DIR", Path(__file__).resolve().parents[1] / "data"))
DATABASE_PATH = DATA_DIR / "echo.db"

if DATABASE_URL:
    import psycopg
    from psycopg.rows import dict_row

    SQL_PLACEHOLDER = "%s"
else:
    SQL_PLACEHOLDER = "?"


def _connect():
    if DATABASE_URL:
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                messages_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def get_conversations():
    initialize_database()
    with _connect() as connection:
        rows = connection.execute(
            "SELECT id, title, updated_at FROM conversations ORDER BY updated_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def get_messages(conversation_id):
    initialize_database()
    with _connect() as connection:
        row = connection.execute(
            f"SELECT messages_json FROM conversations WHERE id = {SQL_PLACEHOLDER}",
            (conversation_id,),
        ).fetchone()
    return json.loads(row["messages_json"]) if row else []


def save_messages(conversation_id, title, messages):
    initialize_database()
    now = datetime.now(timezone.utc).isoformat()
    conversation_id = conversation_id or str(uuid.uuid4())
    payload = json.dumps(messages, ensure_ascii=False)

    with _connect() as connection:
        connection.execute(
            f"""
            INSERT INTO conversations (id, title, messages_json, created_at, updated_at)
            VALUES ({SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER})
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                messages_json = excluded.messages_json,
                updated_at = excluded.updated_at
            """,
            (conversation_id, title, payload, now, now),
        )
    return conversation_id


def delete_conversation(conversation_id):
    initialize_database()
    with _connect() as connection:
        connection.execute(
            f"DELETE FROM conversations WHERE id = {SQL_PLACEHOLDER}",
            (conversation_id,),
        )


initialize_database()
