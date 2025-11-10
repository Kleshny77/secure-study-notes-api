"""Integration tests for file upload endpoint."""

import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def temp_upload_dir():
    """Create temporary upload directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_dir = os.getenv("UPLOAD_DIR")
        os.environ["UPLOAD_DIR"] = tmpdir
        yield tmpdir
        if original_dir:
            os.environ["UPLOAD_DIR"] = original_dir
        else:
            os.environ.pop("UPLOAD_DIR", None)


def test_upload_valid_png(temp_upload_dir):
    """Test uploading a valid PNG file."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"valid png content"
    files = {"file": ("test.png", png_data, "image/png")}
    response = client.post("/upload", files=files)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "path" in body
    assert Path(body["path"]).exists()


def test_upload_valid_jpeg(temp_upload_dir):
    """Test uploading a valid JPEG file."""
    jpeg_data = b"\xff\xd8" + b"valid jpeg content" + b"\xff\xd9"
    files = {"file": ("test.jpg", jpeg_data, "image/jpeg")}
    response = client.post("/upload", files=files)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "path" in body


def test_upload_too_large(temp_upload_dir):
    """Test uploading a file that's too large."""
    from app.upload import MAX_BYTES

    large_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES + 1)
    files = {"file": ("large.png", large_data, "image/png")}
    response = client.post("/upload", files=files)
    assert response.status_code == 400
    body = response.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert "exceeds maximum" in body["detail"].lower()


def test_upload_invalid_type(temp_upload_dir):
    """Test uploading a file with invalid type."""
    invalid_data = b"not_an_image"
    files = {"file": ("fake.png", invalid_data, "image/png")}
    response = client.post("/upload", files=files)
    assert response.status_code == 400
    body = response.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "correlation_id" in body
    assert (
        "not allowed" in body["detail"].lower() or "bad_type" in body["detail"].lower()
    )


def test_upload_fake_png_extension(temp_upload_dir):
    """Test uploading a file with .png extension but wrong content."""
    # File with .png extension but JPEG content
    jpeg_data = b"\xff\xd8" + b"fake jpeg" + b"\xff\xd9"
    files = {"file": ("fake.png", jpeg_data, "image/png")}
    response = client.post("/upload", files=files)
    # Should succeed because magic bytes are correct (JPEG)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    # But saved with .jpg extension
    assert body["path"].endswith(".jpg")


def test_upload_empty_file(temp_upload_dir):
    """Test uploading an empty file."""
    files = {"file": ("empty.png", b"", "image/png")}
    response = client.post("/upload", files=files)
    assert response.status_code == 400
    body = response.json()
    assert "correlation_id" in body
    assert (
        "not allowed" in body["detail"].lower() or "bad_type" in body["detail"].lower()
    )
