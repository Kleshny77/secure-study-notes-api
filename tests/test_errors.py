from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_not_found_item():
    """Test that not found errors use RFC 7807 format."""
    r = client.get("/items/999")
    assert r.status_code == 404
    body = r.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert body["status"] == 404
    assert "not_found" in body["type"] or "Not Found" in body["title"]


def test_validation_error():
    """Test that validation errors use RFC 7807 format."""
    r = client.post("/items", params={"name": ""})
    assert r.status_code == 422
    body = r.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert body["status"] == 422
    assert "validation_error" in body["type"] or "Validation Error" in body["title"]
