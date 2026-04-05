from io import BytesIO
from app.loaders.base import BaseLoader, LoadedDocument


class DocxLoader(BaseLoader):
    extensions = {".docx"}

    def load_bytes(self, filename: str, content: bytes) -> LoadedDocument:
        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError("python-docx is required to ingest DOCX files.") from exc
        document = Document(BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        return LoadedDocument(
            source=filename,
            content=text.strip(),
            extension=".docx",
            metadata={"source_type": "docx"},
        )
