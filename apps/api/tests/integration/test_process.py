from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _upload(content: bytes, filename: str = "sample.txt") -> str:
    response = client.post("/api/documents", files={"file": (filename, content, "text/plain")})
    assert response.status_code == 200
    return response.json()["document"]["id"]


def test_process_safe_mode_returns_optimized_markdown() -> None:
    content = (
        b"Company Confidential\n\n"
        b"# Report\n\n"
        b"Company Confidential\n\n"
        b"Some real content here.\n\n\n\n"
        b"Company Confidential\n\n"
        b"---\n\n"
        b"More real content.\n\n"
        b"Company Confidential"
    )
    doc_id = _upload(content)

    response = client.post(f"/api/documents/{doc_id}/process", json={"mode": "safe"})
    assert response.status_code == 200
    body = response.json()

    assert "Company Confidential" not in body["markdown"] or body["markdown"].count(
        "Company Confidential"
    ) <= 1
    assert body["metrics"]["original_tokens"] >= body["metrics"]["optimized_tokens"]
    assert body["metrics"]["reduction_percent"] >= 0
    assert "cost" in body

    result = client.get(f"/api/documents/{doc_id}/result")
    assert result.status_code == 200
    assert result.json() == body


def test_process_balanced_mode_runs_same_deterministic_stages() -> None:
    doc_id = _upload(b"Hello world.\n\nAnother paragraph.")
    response = client.post(f"/api/documents/{doc_id}/process", json={"mode": "balanced"})
    assert response.status_code == 200
    assert "Hello world." in response.json()["markdown"]


def test_process_aggressive_mode_not_implemented() -> None:
    doc_id = _upload(b"Hello world.")
    response = client.post(f"/api/documents/{doc_id}/process", json={"mode": "aggressive"})
    assert response.status_code == 501
    assert response.json()["code"] == "mode_not_implemented"


def test_process_unknown_document_returns_404() -> None:
    response = client.post("/api/documents/does-not-exist/process", json={"mode": "safe"})
    assert response.status_code == 404
    assert response.json()["code"] == "document_not_found"


def test_result_before_processing_returns_404() -> None:
    doc_id = _upload(b"Not processed yet.")
    response = client.get(f"/api/documents/{doc_id}/result")
    assert response.status_code == 404
