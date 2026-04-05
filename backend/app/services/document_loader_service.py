from pathlib import Path

from app.loaders.base import LoadedDocument
from app.loaders.docx_loader import DocxLoader
from app.loaders.pdf_loader import PdfLoader
from app.loaders.text_loader import TextLoader


class DocumentLoaderService:
    def __init__(self) -> None:
        self.loaders = [TextLoader(), PdfLoader(), DocxLoader()]

    def load_path(self, path: Path) -> LoadedDocument:
        loader = self._resolve_loader(path)
        return loader.load_path(path)

    def load_bytes(self, filename: str, content: bytes) -> LoadedDocument:
        loader = self._resolve_loader(Path(filename))
        return loader.load_bytes(filename, content)

    def _resolve_loader(self, path: Path):
        for loader in self.loaders:
            if loader.supports(path):
                return loader
        raise ValueError(f"Unsupported file type: {path.suffix.lower() or '<none>'}")
