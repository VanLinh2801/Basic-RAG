from app.loaders.base import BaseLoader, LoadedDocument


class TextLoader(BaseLoader):
    extensions = {".txt", ".md"}

    def load_bytes(self, filename: str, content: bytes) -> LoadedDocument:
        text = content.decode("utf-8", errors="ignore").strip()
        extension = filename[filename.rfind(".") :].lower() if "." in filename else ""
        return LoadedDocument(
            source=filename,
            content=text,
            extension=extension,
            metadata={"source_type": extension.lstrip(".") or "text"},
        )
