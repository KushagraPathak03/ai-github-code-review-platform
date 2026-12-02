import pytest
from fastapi.testclient import TestClient

from app.main import MAX_BODY_BYTES, app

client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.json() == {"status": "ok"}
    assert response.headers["x-request-id"]


def test_readiness_in_standalone_mode(monkeypatch):
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    with TestClient(app) as local_client:
        response = local_client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "disabled"}


def test_deterministic_findings():
    payload = {
        "path": "src/example.py",
        "source": "def append(values=[]):\n    try:\n        pass\n    except:\n        pass\n",
    }
    first = client.post("/api/v1/static-reviews", json=payload)
    second = client.post("/api/v1/static-reviews", json=payload)
    assert first.status_code == 200
    assert first.json() == second.json()
    assert [(f["rule_id"], f["start_line"]) for f in first.json()["findings"]] == [
        ("PY003", 1), ("PY002", 4)
    ]


def test_syntax_error_preserves_privacy():
    response = client.post("/api/v1/static-reviews", json={
        "path": "sample.py", "source": "private_value = ['SENSITIVE_MARKER'",
    })
    assert response.status_code == 200
    assert response.json()["findings"][0]["rule_id"] == "PY001"
    assert "SENSITIVE_MARKER" not in response.text


@pytest.mark.parametrize("path", ["../test.py", "/test.py", "test.js", "C:/test.py"])
def test_rejects_unsupported_paths(path):
    response = client.post("/api/v1/static-reviews", json={"path": path, "source": "pass"})
    assert response.status_code == 422


def test_clean_source_is_not_executed():
    response = client.post("/api/v1/static-reviews", json={
        "path": "sample.py", "source": "raise RuntimeError('would fail if executed')",
    })
    assert response.json() == {"findings": []}


def test_streamed_body_limit():
    def fragments():
        yield b"x" * MAX_BODY_BYTES
        yield b"x"

    response = client.post("/api/v1/static-reviews", content=fragments(),
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 413


def test_unsupported_content_type():
    response = client.post("/api/v1/static-reviews", content="pass")
    assert response.status_code == 415
