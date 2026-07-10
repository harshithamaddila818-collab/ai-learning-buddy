"""
====================================================
AI Learning Buddy v5.0
db.py — SQLite persistence layer

Stores one row per topic (topic + difficulty + messages +
progress + last-updated timestamp) so a learner's progress
survives a browser refresh or the app restarting.

Uses only Python's built-in `sqlite3` module — no extra
dependency needed in requirements.txt.
====================================================
"""

import sqlite3
import json
from datetime import datetime

DB_PATH = "learning_history.db"


# =====================================================
# CONNECTION
# =====================================================

def get_connection():
    # check_same_thread=False because Streamlit can call this
    # from more than one internal thread during a single session.
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# =====================================================
# INITIALIZE DATABASE
# =====================================================

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS learning_sessions (
            topic TEXT PRIMARY KEY,
            difficulty TEXT NOT NULL,
            messages TEXT NOT NULL,
            progress INTEGER NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


# =====================================================
# SAVE (INSERT OR UPDATE) A SESSION
# =====================================================

def save_session(topic, difficulty, messages, progress):
    """Saves/overwrites the session for this topic.
    `messages` is the list of {"role": ..., "content": ...} dicts
    from st.session_state.messages — stored as a JSON string."""

    if not topic or not topic.strip():
        return  # nothing meaningful to save yet

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO learning_sessions (topic, difficulty, messages, progress, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(topic) DO UPDATE SET
            difficulty = excluded.difficulty,
            messages = excluded.messages,
            progress = excluded.progress,
            updated_at = excluded.updated_at
        """,
        (
            topic,
            difficulty,
            json.dumps(messages),
            progress,
            datetime.now().isoformat(timespec="seconds"),
        ),
    )

    conn.commit()
    conn.close()


# =====================================================
# LOAD A SINGLE SESSION BY TOPIC
# =====================================================

def load_session(topic):
    """Returns a dict {topic, difficulty, messages, progress, updated_at}
    or None if no saved session exists for this topic.
    Matching is case-insensitive so "Database System" and
    "database system" resume the same session."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT topic, difficulty, messages, progress, updated_at
        FROM learning_sessions
        WHERE LOWER(topic) = LOWER(?)
        """,
        (topic,),
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    return {
        "topic": row[0],
        "difficulty": row[1],
        "messages": json.loads(row[2]),
        "progress": row[3],
        "updated_at": row[4],
    }


# =====================================================
# LIST ALL SAVED TOPICS (for a "Resume" dropdown)
# =====================================================

def get_all_topics():
    """Returns a list of dicts, most recently updated first."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT topic, difficulty, progress, updated_at
        FROM learning_sessions
        ORDER BY updated_at DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "topic": r[0],
            "difficulty": r[1],
            "progress": r[2],
            "updated_at": r[3],
        }
        for r in rows
    ]


# =====================================================
# DELETE A SESSION
# =====================================================

def delete_session(topic):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM learning_sessions WHERE LOWER(topic) = LOWER(?)",
        (topic,),
    )

    conn.commit()
    conn.close()