from contextlib import closing
from pathlib import Path
from uuid import uuid4

from backend.database import get_connection


def _validate_conversation_id(conversation_id: str) -> None:
    if not isinstance(conversation_id, str) or not conversation_id.strip():
        raise ValueError("conversation_id must be a non-empty string.")


def create_conversation(database_path: str | Path = "gesture.db") -> str:
    conversation_id = str(uuid4())

    with closing(get_connection(database_path)) as connection, connection:
        connection.execute(
            "INSERT INTO conversations (conversation_id) VALUES (?)",
            (conversation_id,),
        )

    return conversation_id


def save_message(
    conversation_id: str,
    role: str,
    content: str,
    database_path: str | Path = "gesture.db",
) -> str:
    _validate_conversation_id(conversation_id)
    if role not in ("user", "assistant"):
        raise ValueError("role must be 'user' or 'assistant'.")
    if not isinstance(content, str):
        raise ValueError("content must be a string.")

    message_id = str(uuid4())
    with closing(get_connection(database_path)) as connection, connection:
        connection.execute(
            """
            INSERT INTO messages (message_id, conversation_id, role, content)
            VALUES (?, ?, ?, ?)
            """,
            (message_id, conversation_id, role, content),
        )

    return message_id


def list_messages(
    conversation_id: str,
    database_path: str | Path = "gesture.db",
) -> list[dict[str, str]]:
    _validate_conversation_id(conversation_id)

    with closing(get_connection(database_path)) as connection:
        rows = connection.execute(
            """
            SELECT message_id, conversation_id, role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at, rowid
            """,
            (conversation_id,),
        ).fetchall()

    return [
        {
            "message_id": row[0],
            "conversation_id": row[1],
            "role": row[2],
            "content": row[3],
            "created_at": row[4],
        }
        for row in rows
    ]