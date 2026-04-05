from app.retrieval.chunker import ChunkingService


def test_chunker_creates_multiple_chunks() -> None:
    service = ChunkingService(chunk_size=20, chunk_overlap=5)
    chunks = service.split_text("a" * 50)
    assert len(chunks) >= 3
    assert all(len(chunk) <= 20 for chunk in chunks)


def test_chunker_handles_empty_text() -> None:
    service = ChunkingService(chunk_size=20, chunk_overlap=5)
    assert service.split_text("   ") == []
