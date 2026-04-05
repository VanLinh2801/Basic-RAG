from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.adapters.openai_client import OpenAIClient
from app.adapters.qdrant_client import QdrantVectorStore
from app.core.config import get_settings
from app.core.exceptions import ExternalServiceError
from app.models.schemas import IngestError, IngestResponse
from app.retrieval.chunker import ChunkingService
from app.services.document_loader_service import DocumentLoaderService
from app.utils.files import iter_supported_files, resolve_allowed_scan_path
from app.utils.hashing import chunk_id, document_id


class IngestService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.loader = DocumentLoaderService()
        self.chunker = ChunkingService()
        self.openai_client = OpenAIClient()
        self.vector_store = QdrantVectorStore()

    async def ingest_uploads(self, files: list[UploadFile]) -> IngestResponse:
        documents = [(upload.filename or "uploaded-file", await upload.read()) for upload in files]
        return await self._ingest_documents(documents)

    async def ingest_folder(self, requested_path: str) -> IngestResponse:
        try:
            path = resolve_allowed_scan_path(requested_path, self.settings.allowed_scan_path)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not path.exists():
            raise HTTPException(status_code=404, detail="Folder does not exist.")
        if not path.is_dir():
            raise HTTPException(status_code=400, detail="Path must be a directory.")
        documents = [(file_path.name, file_path.read_bytes()) for file_path in iter_supported_files(path)]
        return await self._ingest_documents(documents, base_path=path)

    async def _ingest_documents(
        self,
        documents: list[tuple[str, bytes]],
        base_path: Path | None = None,
    ) -> IngestResponse:
        response = IngestResponse(documents_total=len(documents))
        try:
            await self.vector_store.ensure_collection()
        except Exception as exc:
            raise ExternalServiceError("Vector store is unavailable.") from exc

        for filename, content in documents:
            source_name = filename
            try:
                loaded = self.loader.load_bytes(filename, content)
                chunks = self.chunker.split_text(loaded.content)
                if not chunks:
                    raise ValueError("Document is empty after extraction.")
                doc_id = document_id(base_path / filename if base_path else filename, content)
                embeddings = await self.openai_client.embed_texts(chunks)
                points = []
                for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                    points.append(
                        {
                            "id": chunk_id(doc_id, index, chunk),
                            "vector": embedding,
                            "payload": {
                                "document_id": doc_id,
                                "source": source_name,
                                "chunk_index": index,
                                "content": chunk,
                                "metadata": loaded.metadata,
                            },
                        }
                    )
                await self.vector_store.upsert_points(points)
                response.documents_succeeded += 1
                response.chunks_upserted += len(points)
            except Exception as exc:
                response.documents_failed += 1
                response.errors.append(IngestError(source=source_name, error=str(exc)))
        return response
