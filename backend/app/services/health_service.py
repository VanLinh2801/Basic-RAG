from app.adapters.openai_client import OpenAIClient
from app.adapters.qdrant_client import QdrantVectorStore
from app.core.config import get_settings
from app.models.schemas import HealthResponse


class HealthService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.openai_client = OpenAIClient()
        self.vector_store = QdrantVectorStore()

    async def get_health(self) -> HealthResponse:
        qdrant_connected, collection_ready = await self.vector_store.healthcheck()
        return HealthResponse(
            status="ok" if qdrant_connected else "degraded",
            app_env=self.settings.app_env,
            openai_configured=self.openai_client.is_configured,
            qdrant_connected=qdrant_connected,
            collection_ready=collection_ready,
        )
