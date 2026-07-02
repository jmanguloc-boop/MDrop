from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_upload_txt_returns_document_meta() -> None:
    content = b"Hello world.\n\nThis is a second paragraph with a few more tokens."
    response = client.post(
        "/api/documents",
        files={"file": ("sample.txt", content, "text/plain")},
    )
    assert response.status_code == 200
    body = response.json()["document"]
    assert body["filename"] == "sample.txt"
    assert body["format"] == "txt"
    assert body["size_bytes"] == len(content)
    assert body["estimated_tokens"] > 0
    assert "id" in body


def test_upload_md_returns_document_meta() -> None:
    content = b"# Title\n\nSome **markdown** content."
    response = client.post(
        "/api/documents",
        files={"file": ("sample.md", content, "text/markdown")},
    )
    assert response.status_code == 200
    body = response.json()["document"]
    assert body["format"] == "md"
    assert body["estimated_tokens"] > 0


def test_upload_unsupported_extension_rejected() -> None:
    response = client.post(
        "/api/documents",
        files={"file": ("sample.exe", b"binary", "application/octet-stream")},
    )
    assert response.status_code == 415
    assert response.json()["code"] == "unsupported_format"


def test_upload_corrupt_pdf_returns_clean_extraction_error() -> None:
    response = client.post(
        "/api/documents",
        files={"file": ("sample.pdf", b"%PDF-1.4 fake", "application/pdf")},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "extraction_failed"


def test_upload_file_too_large_rejected() -> None:
    from app.config import get_settings

    settings = get_settings()
    oversized = b"x" * (settings.max_upload_size_bytes + 1)
    response = client.post(
        "/api/documents",
        files={"file": ("big.txt", oversized, "text/plain")},
    )
    assert response.status_code == 413
    assert response.json()["code"] == "file_too_large"
