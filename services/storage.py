"""SQLite storage for Echo conversations."""

import json
import os
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Render persistent disks can be mounted at /var/data. Locally, Echo uses ./data.
DATA_DIR = Path(os.getenv("ECHO_DATA_DIR", Path(__file__).resolve().parents[1] / "data"))
DATABASE_PATH = DATA_DIR / "echo.db"


def _connect():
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
            "SELECT messages_json FROM conversations WHERE id = ?",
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
            """
            INSERT INTO conversations (id, title, messages_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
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
        connection.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))


initialize_database()
