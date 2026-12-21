import sqlite3
from datetime import datetime

DB_NAME = "database/taskpilot_memory.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            agent_name TEXT,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_conversation(user_message, ai_response, agent_name):
    connection = get_connection()

    connection.execute("""
        INSERT INTO conversations (
            user_message,
            ai_response,
            agent_name,
            created_at
        )
        VALUES (?, ?, ?, ?)
    """, (
        user_message,
        ai_response,
        agent_name,
        datetime.now().isoformat()
    ))

    connection.commit()
    connection.close()


def get_conversation_history(limit=20):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT user_message, ai_response, agent_name, created_at
        FROM conversations
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    history = cursor.fetchall()
    connection.close()

    return history[::-1]


def get_agent_history(agent_name, limit=10):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT user_message, ai_response, agent_name, created_at
        FROM conversations
        WHERE agent_name = ?
        ORDER BY id DESC
        LIMIT ?
    """, (agent_name, limit))

    history = cursor.fetchall()
    connection.close()

    return history[::-1]


def search_conversations(keyword, limit=10, agent_name=None):
    connection = get_connection()

    if agent_name:
        cursor = connection.execute("""
            SELECT user_message, ai_response, agent_name, created_at
            FROM conversations
            WHERE (user_message LIKE ? OR ai_response LIKE ?)
            AND agent_name = ?
            ORDER BY id DESC
            LIMIT ?
        """, (f"%{keyword}%", f"%{keyword}%", agent_name, limit))
    else:
        cursor = connection.execute("""
            SELECT user_message, ai_response, agent_name, created_at
            FROM conversations
            WHERE user_message LIKE ? OR ai_response LIKE ?
            ORDER BY id DESC
            LIMIT ?
        """, (f"%{keyword}%", f"%{keyword}%", limit))

    results = cursor.fetchall()
    connection.close()

    return results[::-1]
