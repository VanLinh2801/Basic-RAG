from dataclasses import dataclass
from pathlib import Path


@dataclass
class LoadedDocument:
    source: str
    content: str
    extension: str
    metadata: dict


class BaseLoader:
    extensions: set[str] = set()

    def supports(self, path: Path) -> bool:
        return path.suffix.lower() in self.extensions

    def load_bytes(self, filename: str, content: bytes) -> LoadedDocument:
        raise NotImplementedError

    def load_path(self, path: Path) -> LoadedDocument:
        return self.load_bytes(path.name, path.read_bytes())
