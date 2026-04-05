from app.models.schemas import RetrievalItem, SourceItem


def format_sources(results: list[RetrievalItem]) -> list[SourceItem]:
    items = []
    for result in results:
        metadata = result.metadata
        items.append(
            SourceItem(
                source=metadata.get("source", "unknown"),
                chunk_index=metadata.get("chunk_index", 0),
                score=result.score,
                document_id=metadata.get("document_id", ""),
                page=metadata.get("page"),
                snippet=result.content[:240],
                metadata=metadata,
            )
        )
    return items
