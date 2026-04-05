from io import BytesIO
from app.loaders.base import BaseLoader, LoadedDocument


class PdfLoader(BaseLoader):
    extensions = {".pdf"}

    def load_bytes(self, filename: str, content: bytes) -> LoadedDocument:
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("pypdf is required to ingest PDF files.") from exc
        reader = PdfReader(BytesIO(content))
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(f"[Page {index}]\n{text}")
        return LoadedDocument(
            source=filename,
            content="\n\n".join(pages).strip(),
            extension=".pdf",
            metadata={"source_type": "pdf", "pages": len(reader.pages)},
        )
