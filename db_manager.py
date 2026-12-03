import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "rag_chatbot_db"),
        charset="utf8mb4",
    )


def ensure_session(session_id: str, title: str = "New Conversation"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT IGNORE INTO chat_sessions (session_id, title)
        VALUES (%s, %s)
        """,
        (session_id, title[:250]),
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_session_title(session_id: str, title: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE chat_sessions SET title = %s WHERE session_id = %s",
        (title[:250], session_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


def log_message(
    session_id: str, role: str, language: str, content: str, sources: list[str] | None = None
):
    conn = get_connection()
    cursor = conn.cursor()
    sources_str = ", ".join(sources) if sources else None
    cursor.execute(
        """
        INSERT INTO chat_messages (session_id, role, language, content, sources)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (session_id, role, language, content, sources_str),
    )
    conn.commit()
    cursor.close()
    conn.close()


def get_all_sessions() -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT session_id, title, created_at FROM chat_sessions ORDER BY created_at DESC"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_session_history(session_id: str) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT role, language, content, sources, created_at
        FROM chat_messages
        WHERE session_id = %s
        ORDER BY id ASC
        """,
        (session_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows