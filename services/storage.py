"""Database storage for Echo accounts and private conversations."""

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
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                messages_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        if DATABASE_URL:
            columns = connection.execute("""
                SELECT column_name FROM information_schema.columns
                WHERE table_name = 'conversations'
            """).fetchall()
            names = {row["column_name"] for row in columns}
        else:
            names = {row["name"] for row in connection.execute("PRAGMA table_info(conversations)").fetchall()}
        if "user_id" not in names:
            connection.execute("ALTER TABLE conversations ADD COLUMN user_id TEXT")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_conversations_user_updated ON conversations(user_id, updated_at)")


def create_user(email, password_hash):
    initialize_database()
    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as connection:
        existing_users = connection.execute("SELECT COUNT(*) AS total FROM users").fetchone()["total"]
        connection.execute(
            f"INSERT INTO users (id, email, password_hash, created_at) VALUES ({SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER})",
            (user_id, email, password_hash, now),
        )
        if existing_users == 0:
            connection.execute(
                f"UPDATE conversations SET user_id = {SQL_PLACEHOLDER} WHERE user_id IS NULL",
                (user_id,),
            )
        row = connection.execute(
            f"SELECT id, email FROM users WHERE id = {SQL_PLACEHOLDER}", (user_id,)
        ).fetchone()
    return dict(row)


def get_user_by_email(email):
    initialize_database()
    with _connect() as connection:
        row = connection.execute(
            f"SELECT id, email, password_hash FROM users WHERE email = {SQL_PLACEHOLDER}",
            (email,),
        ).fetchone()
    return dict(row) if row else None


def get_conversations(user_id):
    initialize_database()
    with _connect() as connection:
        rows = connection.execute(
            f"SELECT id, title, updated_at FROM conversations WHERE user_id = {SQL_PLACEHOLDER} ORDER BY updated_at DESC",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_messages(conversation_id, user_id):
    initialize_database()
    with _connect() as connection:
        row = connection.execute(
            f"SELECT messages_json FROM conversations WHERE id = {SQL_PLACEHOLDER} AND user_id = {SQL_PLACEHOLDER}",
            (conversation_id, user_id),
        ).fetchone()
    return json.loads(row["messages_json"]) if row else []


def save_messages(user_id, conversation_id, title, messages):
    initialize_database()
    now = datetime.now(timezone.utc).isoformat()
    conversation_id = conversation_id or str(uuid.uuid4())
    payload = json.dumps(messages, ensure_ascii=False)
    with _connect() as connection:
        connection.execute(
            f"""INSERT INTO conversations (id, user_id, title, messages_json, created_at, updated_at)
            VALUES ({SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER}, {SQL_PLACEHOLDER})
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                messages_json = excluded.messages_json,
                updated_at = excluded.updated_at
            WHERE conversations.user_id = excluded.user_id""",
            (conversation_id, user_id, title, payload, now, now),
        )
    return conversation_id


def delete_conversation(conversation_id, user_id):
    initialize_database()
    with _connect() as connection:
        connection.execute(
            f"DELETE FROM conversations WHERE id = {SQL_PLACEHOLDER} AND user_id = {SQL_PLACEHOLDER}",
            (conversation_id, user_id),
        )


initialize_database()
