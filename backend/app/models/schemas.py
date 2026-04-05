from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[ChatMessage] = Field(default_factory=list)
    top_k: int | None = Field(default=None, ge=1, le=20)
    score_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    stream: bool = False


class WebSocketChatRequest(BaseModel):
    type: Literal["chat"]
    message: str = Field(min_length=1)
    history: list[ChatMessage] = Field(default_factory=list)
    top_k: int | None = Field(default=None, ge=1, le=20)
    score_threshold: float | None = Field(default=None, ge=0.0, le=1.0)

    def to_chat_request(self) -> ChatRequest:
        return ChatRequest(
            message=self.message,
            history=self.history,
            top_k=self.top_k,
            score_threshold=self.score_threshold,
            stream=True,
        )


class SourceItem(BaseModel):
    source: str
    chunk_index: int
    score: float
    document_id: str
    page: int | None = None
    snippet: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalItem(BaseModel):
    id: str
    score: float
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatUsage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem] = Field(default_factory=list)
    retrieval: list[RetrievalItem] = Field(default_factory=list)
    usage: ChatUsage | None = None
    grounded: bool = False


class WebSocketAckEvent(BaseModel):
    type: Literal["ack"] = "ack"


class WebSocketTokenEvent(BaseModel):
    type: Literal["token"] = "token"
    token: str


class WebSocketDoneEvent(BaseModel):
    type: Literal["done"] = "done"
    sources: list[SourceItem] = Field(default_factory=list)
    retrieval: list[RetrievalItem] = Field(default_factory=list)
    grounded: bool = False
    usage: ChatUsage | None = None


class WebSocketErrorEvent(BaseModel):
    type: Literal["error"] = "error"
    message: str


class IngestError(BaseModel):
    source: str
    error: str


class IngestResponse(BaseModel):
    documents_total: int = 0
    documents_succeeded: int = 0
    documents_failed: int = 0
    chunks_upserted: int = 0
    errors: list[IngestError] = Field(default_factory=list)


class FolderScanRequest(BaseModel):
    path: str


class HealthResponse(BaseModel):
    status: str
    app_env: str
    openai_configured: bool
    qdrant_connected: bool
    collection_ready: bool
