from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.models.schemas import ChatUsage


class OpenAIClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        api_key = self.settings.openai_api_key.get_secret_value() if self.settings.openai_api_key else None
        self.client = AsyncOpenAI(api_key=api_key) if api_key else None

    @property
    def is_configured(self) -> bool:
        return bool(self.client)

    async def embed_text(self, text: str) -> list[float]:
        embeddings = await self.embed_texts([text])
        return embeddings[0]

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not self.client:
            raise RuntimeError("OpenAI API key is not configured.")
        response = await self.client.embeddings.create(model=self.settings.openai_embedding_model, input=texts)
        return [item.embedding for item in response.data]

    async def generate(self, prompt: str, system_prompt: str) -> tuple[str, ChatUsage | None]:
        if not self.client:
            raise RuntimeError("OpenAI API key is not configured.")
        response = await self.client.responses.create(
            model=self.settings.openai_chat_model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        usage = response.usage
        return response.output_text, ChatUsage(
            input_tokens=getattr(usage, "input_tokens", None),
            output_tokens=getattr(usage, "output_tokens", None),
            total_tokens=getattr(usage, "total_tokens", None),
        )

    async def stream_generate(self, prompt: str, system_prompt: str) -> AsyncIterator[str]:
        if not self.client:
            raise RuntimeError("OpenAI API key is not configured.")
        async with self.client.responses.stream(
            model=self.settings.openai_chat_model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        ) as stream:
            async for event in stream:
                if event.type == "response.output_text.delta":
                    yield event.delta
