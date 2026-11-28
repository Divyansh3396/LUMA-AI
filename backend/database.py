# ============================================================
# LUMA DATABASE
# PostgreSQL 18 + psycopg 3
#
# Keeps the existing public function names compatible while adding:
# - safe schema initialization and database health checks
# - conversation listing/deletion and message search
# - long-term memory search/update/delete
# - preference update/delete
# - consistent parameterized SQL and bounded query limits
#
# Configure with environment variables:
# LUMA_DB_HOST, LUMA_DB_PORT, LUMA_DB_CONNECT_TIMEOUT,
# LUMA_DB_NAME, LUMA_DB_USER, LUMA_DB_PASSWORD
# ============================================================

import os
from typing import Any, Optional

import psycopg
from psycopg.rows import dict_row


DB_HOST = os.getenv("LUMA_DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("LUMA_DB_PORT", "5432"))
DB_CONNECT_TIMEOUT = max(1, int(os.getenv("LUMA_DB_CONNECT_TIMEOUT", "3")))
DB_NAME = os.getenv("LUMA_DB_NAME", "nova_ai")
DB_USER = os.getenv("LUMA_DB_USER", "postgres")
DB_PASSWORD = os.getenv("LUMA_DB_PASSWORD", os.getenv("POSTGRES_PASSWORD", ""))


# ============================================================
# CONNECTION
# ============================================================

def get_connection():
    """Return a psycopg 3 connection using dictionary-style rows."""
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        connect_timeout=DB_CONNECT_TIMEOUT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        row_factory=dict_row,
    )


# ============================================================
# SCHEMA INITIALIZATION
# ============================================================

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS conversations (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL DEFAULT 'LUMA Conversation',
    language TEXT NOT NULL DEFAULT 'en',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS memories (
    id BIGSERIAL PRIMARY KEY,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'general',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_preferences (
    id BIGSERIAL PRIMARY KEY,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation_id_id
    ON messages (conversation_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_memories_key_id
    ON memories (key, id DESC);
CREATE INDEX IF NOT EXISTS idx_memories_category
    ON memories (category);
CREATE INDEX IF NOT EXISTS idx_user_preferences_key_id
    ON user_preferences (key, id DESC);
"""


def initialize_database() -> bool:
    """
    Create the tables and indexes if missing.
    Safe to run repeatedly. It does not delete or reset existing data.
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                # Execute statements separately for reliable psycopg 3 behavior.
                for statement in _SCHEMA_SQL.split(";"):
                    if statement.strip():
                        cur.execute(statement)
        return True
    except Exception as exc:
        print("DATABASE INITIALIZATION ERROR:", exc)
        return False


# ============================================================
# DATABASE TEST
# ============================================================

def test_database() -> bool:
    """Check connectivity and confirm the database schema is ready."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                row = cur.fetchone()
                if not row or row["ok"] != 1:
                    return False
        return initialize_database()
    except Exception as exc:
        print("DATABASE ERROR:", exc)
        return False


def get_database_status() -> dict:
    """Return a safe status object without exposing credentials."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT current_database() AS database,
                           current_user AS username,
                           version() AS server_version
                    """
                )
                row = cur.fetchone()
        return {"ok": True, **row}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


# ============================================================
# CONVERSATIONS
# ============================================================

def create_conversation(title: str = "LUMA Conversation", language: str = "en"):
    title = str(title).strip() or "LUMA Conversation"
    language = str(language).strip() or "en"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO conversations (title, language)
                VALUES (%s, %s)
                RETURNING id
                """,
                (title, language),
            )
            row = cur.fetchone()
            return row["id"]


def update_conversation_language(conversation_id, language) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE conversations
                SET language = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (str(language).strip() or "en", conversation_id),
            )
            return cur.rowcount > 0


def update_conversation_title(conversation_id, title) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE conversations
                SET title = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (str(title).strip() or "LUMA Conversation", conversation_id),
            )
            return cur.rowcount > 0


def get_conversations(limit: int = 50):
    limit = max(1, min(int(limit), 200))
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id, c.title, c.language, c.created_at, c.updated_at,
                       COUNT(m.id)::BIGINT AS message_count
                FROM conversations c
                LEFT JOIN messages m ON m.conversation_id = c.id
                GROUP BY c.id
                ORDER BY c.updated_at DESC, c.id DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall()


def delete_conversation(conversation_id) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM conversations WHERE id = %s", (conversation_id,))
            return cur.rowcount > 0


# ============================================================
# MESSAGES
# ============================================================

def save_message(conversation_id, role, content):
    role = str(role).strip()
    content = str(content)
    if not role:
        raise ValueError("role must not be empty")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (conversation_id, role, content),
            )
            row = cur.fetchone()
            message_id = row["id"]
            cur.execute(
                "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (conversation_id,),
            )
            return message_id


def get_recent_messages(conversation_id, limit: int = 20):
    limit = max(1, min(int(limit), 500))
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY id DESC
                LIMIT %s
                """,
                (conversation_id, limit),
            )
            rows = cur.fetchall()
    rows.reverse()
    return rows


def search_messages(query: str, limit: int = 20):
    query = str(query).strip()
    if not query:
        return []
    limit = max(1, min(int(limit), 100))
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT m.id, m.conversation_id, c.title AS conversation_title,
                       m.role, m.content, m.created_at
                FROM messages m
                JOIN conversations c ON c.id = m.conversation_id
                WHERE m.content ILIKE %s
                ORDER BY m.id DESC
                LIMIT %s
                """,
                (f"%{query}%", limit),
            )
            return cur.fetchall()


# ============================================================
# LONG-TERM MEMORIES
# ============================================================

def save_memory(key, value, category: str = "general"):
    """
    Save a memory. For compatibility, each call creates a new row;
    get_memory() returns the newest row for the requested key.
    """
    key = str(key).strip()
    if not key:
        raise ValueError("memory key must not be empty")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO memories (key, value, category)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (key, str(value), str(category).strip() or "general"),
            )
            return cur.fetchone()["id"]


def get_memory(key):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, key, value, category, created_at, updated_at
                FROM memories
                WHERE key = %s
                ORDER BY id DESC
                LIMIT 1
                """,
                (key,),
            )
            return cur.fetchone()


def get_all_memories(limit: int = 500):
    limit = max(1, min(int(limit), 2000))
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, key, value, category, created_at, updated_at
                FROM memories
                ORDER BY id ASC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall()


def search_memories(query: str, category: Optional[str] = None, limit: int = 20):
    """Case-insensitive search across memory keys, values, and categories."""
    query = str(query).strip()
    limit = max(1, min(int(limit), 100))
    pattern = f"%{query}%"
    with get_connection() as conn:
        with conn.cursor() as cur:
            if category:
                cur.execute(
                    """
                    SELECT id, key, value, category, created_at, updated_at
                    FROM memories
                    WHERE category = %s
                      AND (key ILIKE %s OR value ILIKE %s)
                    ORDER BY id DESC
                    LIMIT %s
                    """,
                    (str(category), pattern, pattern, limit),
                )
            else:
                cur.execute(
                    """
                    SELECT id, key, value, category, created_at, updated_at
                    FROM memories
                    WHERE key ILIKE %s OR value ILIKE %s OR category ILIKE %s
                    ORDER BY id DESC
                    LIMIT %s
                    """,
                    (pattern, pattern, pattern, limit),
                )
            return cur.fetchall()


def update_memory(memory_id, value, category: Optional[str] = None) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            if category is None:
                cur.execute(
                    """
                    UPDATE memories
                    SET value = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    """,
                    (str(value), memory_id),
                )
            else:
                cur.execute(
                    """
                    UPDATE memories
                    SET value = %s, category = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    """,
                    (str(value), str(category).strip() or "general", memory_id),
                )
            return cur.rowcount > 0


def delete_memory(memory_id) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM memories WHERE id = %s", (memory_id,))
            return cur.rowcount > 0


def delete_memories_by_key(key) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM memories WHERE key = %s", (key,))
            return cur.rowcount


# ============================================================
# USER PREFERENCES
# ============================================================

def save_preference(key, value):
    """Save a preference row; the newest value wins in get_preference()."""
    key = str(key).strip()
    if not key:
        raise ValueError("preference key must not be empty")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_preferences (key, value)
                VALUES (%s, %s)
                RETURNING id
                """,
                (key, str(value)),
            )
            return cur.fetchone()["id"]


def get_preference(key):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, key, value, created_at, updated_at
                FROM user_preferences
                WHERE key = %s
                ORDER BY id DESC
                LIMIT 1
                """,
                (key,),
            )
            return cur.fetchone()


def get_all_preferences(limit: int = 500):
    limit = max(1, min(int(limit), 2000))
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, key, value, created_at, updated_at
                FROM user_preferences
                ORDER BY key ASC, id DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall()


def delete_preference(key) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM user_preferences WHERE key = %s", (key,))
            return cur.rowcount
