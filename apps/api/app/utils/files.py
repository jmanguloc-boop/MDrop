import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.config import Settings
from app.core.errors import FileTooLargeError, UnsupportedFormatError


def detect_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def validate_upload(filename: str, size_bytes: int, settings: Settings) -> str:
    """Returns the validated extension, or raises a typed MDropError."""
    ext = detect_extension(filename)
    if ext not in settings.allowed_extensions:
        raise UnsupportedFormatError(f"Unsupported file type '{ext or 'unknown'}'")
    if size_bytes > settings.max_upload_size_bytes:
        raise FileTooLargeError(f"File exceeds the {settings.max_upload_size_bytes} byte limit")
    return ext


@contextmanager
def temp_workspace(suffix: str, content: bytes) -> Iterator[Path]:
    """Short-lived temp file for extractors that need a filesystem path
    (PyMuPDF, python-docx, etc). Deleted on exit — nothing persists.
    """
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(content)
        path = Path(tmp.name)
    try:
        yield path
    finally:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass  # best-effort cleanup; a locked handle shouldn't mask the real error
