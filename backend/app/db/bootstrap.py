from app.adapters.qdrant_client import QdrantVectorStore


async def ensure_vector_store() -> None:
    store = QdrantVectorStore()
    await store.ensure_collection()
