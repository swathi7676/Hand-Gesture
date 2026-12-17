from contextlib import closing
from pathlib import Path
from uuid import uuid4

from backend.database import get_connection


MAX_DOCUMENT_SIZE = 1024 * 1024
SUPPORTED_CONTENT_TYPES = {
    ".txt": "text/plain",
    ".md": "text/markdown",
}


def ingest_document(
    filename: str,
    content: bytes,
    database_path: str | Path = "gesture.db",
) -> dict[str, str | int]:
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename must be a non-empty string.")
    if not isinstance(content, bytes):
        raise ValueError("document content must be bytes.")

    safe_filename = Path(filename).name
    extension = Path(safe_filename).suffix.lower()
    content_type = SUPPORTED_CONTENT_TYPES.get(extension)
    if content_type is None:
        raise ValueError("Only .txt and .md documents are supported.")

    file_size = len(content)
    if file_size > MAX_DOCUMENT_SIZE:
        raise ValueError("Document exceeds the 1 MiB size limit.")

    try:
        extracted_text = content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Document must be UTF-8 encoded.") from error

    document_id = str(uuid4())
    with closing(get_connection(database_path)) as connection, connection:
        connection.execute(
            """
            INSERT INTO documents (document_id, filename, content_type, file_size)
            VALUES (?, ?, ?, ?)
            """,
            (document_id, safe_filename, content_type, file_size),
        )

    return {
        "document_id": document_id,
        "filename": safe_filename,
        "content_type": content_type,
        "file_size": file_size,
        "text": extracted_text,
    }