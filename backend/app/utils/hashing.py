from hashlib import sha256
from pathlib import Path


def document_id(source: str | Path, content: bytes) -> str:
    return sha256(f"{source}".encode("utf-8") + content).hexdigest()


def chunk_id(doc_id: str, chunk_index: int, content: str) -> str:
    return sha256(f"{doc_id}:{chunk_index}:{content}".encode("utf-8")).hexdigest()
