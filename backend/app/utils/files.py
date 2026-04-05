from pathlib import Path


SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


def iter_supported_files(folder: Path):
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield path


def resolve_allowed_scan_path(requested_path: str, allowed_root: Path) -> Path:
    candidate = Path(requested_path)
    if not candidate.is_absolute():
        candidate = (allowed_root / candidate).resolve()
    else:
        candidate = candidate.resolve()
    allowed_root = allowed_root.resolve()
    if allowed_root == candidate or allowed_root in candidate.parents:
        return candidate
    raise ValueError("Requested path is outside the allowed scan root.")
