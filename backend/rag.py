import re
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from backend.database import get_connection


def _validate_document_id(document_id: str) -> None:
    if not isinstance(document_id, str) or not document_id.strip():
        raise ValueError("document_id must be a non-empty string.")


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold()))


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 100,
) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("text must be a string.")
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer.")
    if not isinstance(overlap, int) or isinstance(overlap, bool) or overlap < 0:
        raise ValueError("overlap must be a non-negative integer.")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap

    return chunks


def store_document_chunks(
    document_id: str,
    text: str,
    database_path: str | Path = "gesture.db",
    chunk_size: int = 1000,
    overlap: int = 100,
) -> list[dict[str, str | int]]:
    _validate_document_id(document_id)
    chunks = chunk_text(text, chunk_size, overlap)

    stored_chunks = [
        {
            "chunk_id": str(uuid4()),
            "document_id": document_id,
            "chunk_index": chunk_index,
            "content": content,
        }
        for chunk_index, content in enumerate(chunks)
    ]

    with closing(get_connection(database_path)) as connection, connection:
        document = connection.execute(
            "SELECT 1 FROM documents WHERE document_id = ?",
            (document_id,),
        ).fetchone()
        if document is None:
            raise ValueError("document_id does not exist.")

        connection.execute(
            "DELETE FROM document_chunks WHERE document_id = ?",
            (document_id,),
        )
        connection.executemany(
            """
            INSERT INTO document_chunks
                (chunk_id, document_id, chunk_index, content)
            VALUES (?, ?, ?, ?)
            """,
            [
                (
                    chunk["chunk_id"],
                    chunk["document_id"],
                    chunk["chunk_index"],
                    chunk["content"],
                )
                for chunk in stored_chunks
            ],
        )

    return stored_chunks


def search_chunks(
    query: str,
    limit: int = 5,
    database_path: str | Path = "gesture.db",
) -> list[dict[str, str | int]]:
    if not isinstance(query, str):
        raise ValueError("query must be a string.")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    query_terms = _tokens(query)
    if not query_terms:
        return []

    with closing(get_connection(database_path)) as connection:
        rows = connection.execute(
            """
            SELECT chunk_id, document_id, chunk_index, content
            FROM document_chunks
            ORDER BY document_id, chunk_index
            """
        ).fetchall()

    results = []
    for chunk_id, document_id, chunk_index, content in rows:
        score = len(query_terms & _tokens(content))
        if score:
            results.append(
                {
                    "chunk_id": chunk_id,
                    "document_id": document_id,
                    "chunk_index": chunk_index,
                    "content": content,
                    "score": score,
                }
            )

    results.sort(
        key=lambda result: (
            -result["score"],
            result["document_id"],
            result["chunk_index"],
        )
    )
    return results[:limit]