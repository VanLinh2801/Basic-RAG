from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, PointStruct, VectorParams

from app.core.config import get_settings
from app.models.schemas import RetrievalItem


class QdrantVectorStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        api_key = self.settings.qdrant_api_key.get_secret_value() if self.settings.qdrant_api_key else None
        self.client = AsyncQdrantClient(
            url=self.settings.qdrant_url,
            api_key=api_key,
        )

    async def ensure_collection(self) -> None:
        collections = await self.client.get_collections()
        names = {collection.name for collection in collections.collections}
        if self.settings.qdrant_collection not in names:
            await self.client.create_collection(
                collection_name=self.settings.qdrant_collection,
                vectors_config=VectorParams(
                    size=self.settings.embedding_dimensions,
                    distance=Distance.COSINE,
                ),
            )

    async def upsert_points(self, points: list[dict]) -> None:
        await self.client.upsert(
            collection_name=self.settings.qdrant_collection,
            points=[PointStruct(**point) for point in points],
        )

    async def search(self, vector: list[float], top_k: int, score_threshold: float) -> list[RetrievalItem]:
        results = await self.client.search(
            collection_name=self.settings.qdrant_collection,
            query_vector=vector,
            limit=top_k,
            score_threshold=score_threshold,
            with_payload=True,
        )
        items = []
        for result in results:
            payload = result.payload or {}
            items.append(
                RetrievalItem(
                    id=str(result.id),
                    score=float(result.score),
                    content=payload.get("content", ""),
                    metadata={
                        "document_id": payload.get("document_id", ""),
                        "source": payload.get("source", "unknown"),
                        "chunk_index": payload.get("chunk_index", 0),
                        **payload.get("metadata", {}),
                    },
                )
            )
        return items

    async def healthcheck(self) -> tuple[bool, bool]:
        try:
            collections = await self.client.get_collections()
            names = {collection.name for collection in collections.collections}
            return True, self.settings.qdrant_collection in names
        except Exception:
            return False, False
