from collections.abc import AsyncIterator

from app.core.exceptions import ExternalServiceError
from app.adapters.openai_client import OpenAIClient
from app.adapters.qdrant_client import QdrantVectorStore
from app.core.config import get_settings
from app.models.schemas import ChatRequest, ChatResponse, RetrievalItem
from app.prompts.rag import SYSTEM_PROMPT, build_rag_prompt
from app.retrieval.formatter import format_sources
from app.utils.streaming import sse_event


class ChatService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.openai_client = OpenAIClient()
        self.vector_store = QdrantVectorStore()

    async def chat(self, payload: ChatRequest) -> ChatResponse:
        try:
            retrieval, prompt = await self._prepare_chat(payload)
            answer, usage = await self.openai_client.generate(prompt, SYSTEM_PROMPT)
            return ChatResponse(
                answer=answer,
                sources=format_sources(retrieval),
                retrieval=retrieval,
                usage=usage,
                grounded=bool(retrieval),
            )
        except Exception as exc:
            raise ExternalServiceError("Chat provider or vector store is unavailable.") from exc

    async def stream_chat(self, payload: ChatRequest) -> AsyncIterator[str]:
        async for event in self.stream_chat_events(payload):
            event_type = event.pop("type")
            yield sse_event(event_type, event)

    async def stream_chat_events(self, payload: ChatRequest) -> AsyncIterator[dict]:
        try:
            retrieval, prompt = await self._prepare_chat(payload)
            async for token in self.openai_client.stream_generate(prompt, SYSTEM_PROMPT):
                yield {"type": "token", "token": token}
            yield {
                "type": "done",
                **self._build_stream_metadata(retrieval),
            }
        except Exception:
            yield {"type": "error", "message": "Chat provider or vector store is unavailable."}

    async def _prepare_chat(self, payload: ChatRequest) -> tuple[list[RetrievalItem], str]:
        retrieval = await self._retrieve(payload)
        prompt = self._build_prompt(payload, retrieval)
        return retrieval, prompt

    def _build_stream_metadata(self, retrieval: list[RetrievalItem]) -> dict:
        return {
            "sources": [source.model_dump() for source in format_sources(retrieval)],
            "retrieval": [item.model_dump() for item in retrieval],
            "grounded": bool(retrieval),
            "usage": None,
        }

    async def _retrieve(self, payload: ChatRequest) -> list[RetrievalItem]:
        embedding = await self.openai_client.embed_text(payload.message)
        top_k = payload.top_k or self.settings.top_k
        threshold = payload.score_threshold if payload.score_threshold is not None else self.settings.score_threshold
        return await self.vector_store.search(embedding, top_k=top_k, score_threshold=threshold)

    def _build_prompt(self, payload: ChatRequest, retrieval: list[RetrievalItem]) -> str:
        history = payload.history[-self.settings.max_history_messages :]
        history_lines = [f"{item.role}: {item.content}" for item in history]
        context_blocks = [
            f"Source: {item.metadata.get('source', 'unknown')}\nContent: {item.content}"
            for item in retrieval
        ]
        if history_lines:
            context_blocks.insert(0, "Conversation history:\n" + "\n".join(history_lines))
        return build_rag_prompt(payload.message, context_blocks)
