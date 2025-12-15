"""Integration tests for file upload endpoint."""

import os
import tempfile
import uuid
from pathlib import Path

import pytest


def get_unique_username():
    """Generate unique username for tests."""
    return f"user_{uuid.uuid4().hex[:8]}"


def get_auth_token(client, username=None):
    """Register user and get auth token."""
    if username is None:
        username = get_unique_username()
    client.post(
        "/api/v1/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "testpassword123",
        },
    )
    login_response = client.post(
        "/api/v1/login", data={"username": username, "password": "testpassword123"}
    )
    return login_response.json()["access_token"]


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


def test_upload_valid_png(client, temp_upload_dir):
    """Test uploading a valid PNG file."""
    token = get_auth_token(client)
    png_data = b"\x89PNG\r\n\x1a\n" + b"valid png content"
    files = {"file": ("test.png", png_data, "image/png")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "path" in body
    assert Path(body["path"]).exists()


def test_upload_valid_jpeg(client, temp_upload_dir):
    """Test uploading a valid JPEG file."""
    token = get_auth_token(client)
    jpeg_data = b"\xff\xd8" + b"valid jpeg content" + b"\xff\xd9"
    files = {"file": ("test.jpg", jpeg_data, "image/jpeg")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "path" in body


def test_upload_too_large(client, temp_upload_dir):
    """Test uploading a file that's too large."""
    from app.upload import MAX_BYTES

    token = get_auth_token(client)
    large_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES + 1)
    files = {"file": ("large.png", large_data, "image/png")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400
    body = response.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert "exceeds maximum" in body["detail"].lower()


def test_upload_invalid_type(client, temp_upload_dir):
    """Test uploading a file with invalid type."""
    token = get_auth_token(client)
    invalid_data = b"not_an_image"
    files = {"file": ("fake.png", invalid_data, "image/png")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400
    body = response.json()
    # Check RFC 7807 format
    assert "type" in body
    assert "correlation_id" in body
    assert (
        "not allowed" in body["detail"].lower() or "bad_type" in body["detail"].lower()
    )


def test_upload_fake_png_extension(client, temp_upload_dir):
    """Test uploading a file with .png extension but wrong content."""
    token = get_auth_token(client)
    # File with .png extension but JPEG content
    jpeg_data = b"\xff\xd8" + b"fake jpeg" + b"\xff\xd9"
    files = {"file": ("fake.png", jpeg_data, "image/png")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    # Should succeed because magic bytes are correct (JPEG)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    # But saved with .jpg extension
    assert body["path"].endswith(".jpg")


def test_upload_empty_file(client, temp_upload_dir):
    """Test uploading an empty file."""
    token = get_auth_token(client)
    files = {"file": ("empty.png", b"", "image/png")}
    response = client.post(
        "/upload", files=files, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400
    body = response.json()
    assert "correlation_id" in body
    assert (
        "not allowed" in body["detail"].lower() or "bad_type" in body["detail"].lower()
    )


def test_upload_requires_auth(client, temp_upload_dir):
    """Test that upload endpoint requires authentication."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"valid png content"
    files = {"file": ("test.png", png_data, "image/png")}
    response = client.post("/upload", files=files)
    assert response.status_code == 401
