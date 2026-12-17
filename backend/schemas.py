from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=128,
    )


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    content_type: str
    file_size: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentMetadata]