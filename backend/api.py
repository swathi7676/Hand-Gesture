import sqlite3
from contextlib import asynccontextmanager, closing
from typing import Any, AsyncIterator

from fastapi import FastAPI, HTTPException

from backend.database import get_connection, initialize_database
from backend.history import create_conversation, list_messages, save_message
from backend.schemas import ChatRequest


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def get_health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/chat")
def chat(request: ChatRequest) -> dict[str, Any]:
    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Message must not be blank.")
    if request.conversation_id is not None and not request.conversation_id.strip():
        raise HTTPException(status_code=422, detail="Conversation ID must not be blank.")

    try:
        conversation_id = request.conversation_id
        if conversation_id is None:
            conversation_id = create_conversation()
        message_id = save_message(conversation_id, "user", request.message)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=404, detail="Conversation was not found.")
    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Conversation storage is unavailable.",
        )
    except ValueError:
        raise HTTPException(status_code=422, detail="Chat request is invalid.")

    return {
        "status": "ai_not_configured",
        "conversation_id": conversation_id,
        "message_id": message_id,
        "message": "Your message was saved, but no AI response was generated because no model provider is configured.",
    }


@app.get("/history/{conversation_id}")
def get_history(conversation_id: str) -> dict[str, Any]:
    if not conversation_id.strip():
        raise HTTPException(status_code=422, detail="Conversation ID must not be blank.")

    try:
        with closing(get_connection()) as connection:
            conversation = connection.execute(
                "SELECT 1 FROM conversations WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation was not found.")

        messages = list_messages(conversation_id)
    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Conversation storage is unavailable.",
        )
    except ValueError:
        raise HTTPException(status_code=422, detail="Conversation ID is invalid.")

    return {
        "conversation_id": conversation_id,
        "messages": messages,
    }