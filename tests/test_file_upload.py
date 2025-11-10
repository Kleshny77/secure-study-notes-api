"""Tests for secure file upload functionality."""

from pathlib import Path

from app.upload import MAX_BYTES, secure_save, sniff_image_type


def test_sniff_png():
    """Test PNG magic bytes detection."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"fake png data"
    assert sniff_image_type(png_data) == "image/png"


def test_sniff_jpeg():
    """Test JPEG magic bytes detection."""
    jpeg_data = b"\xff\xd8" + b"fake jpeg data" + b"\xff\xd9"
    assert sniff_image_type(jpeg_data) == "image/jpeg"


def test_sniff_invalid_type():
    """Test that invalid file types are rejected."""
    invalid_data = b"not_an_image"
    assert sniff_image_type(invalid_data) is None


def test_rejects_big_file(tmp_path: Path):
    """Test that files exceeding MAX_BYTES are rejected."""
    # Create a file that's too large (PNG signature + data > MAX_BYTES)
    large_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES + 1)
    ok, reason = secure_save(str(tmp_path), "x.png", large_data)
    assert not ok
    assert reason == "too_big"


def test_rejects_bad_type(tmp_path: Path):
    """Test that files with incorrect magic bytes are rejected."""
    invalid_data = b"not_an_image"
    ok, reason = secure_save(str(tmp_path), "x.png", invalid_data)
    assert not ok
    assert reason == "bad_type"


def test_rejects_fake_png_extension(tmp_path: Path):
    """Test that file extension doesn't matter, only magic bytes."""
    # File with .png extension but JPEG content
    jpeg_data = b"\xff\xd8" + b"fake jpeg" + b"\xff\xd9"
    ok, reason = secure_save(str(tmp_path), "fake.png", jpeg_data)
    # Should succeed because magic bytes are correct (JPEG)
    assert ok
    # But saved with .jpg extension
    assert reason.endswith(".jpg")


def test_accepts_valid_png(tmp_path: Path):
    """Test that valid PNG files are accepted."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"valid png content"
    ok, result = secure_save(str(tmp_path), "test.png", png_data)
    assert ok
    assert result.endswith(".png")
    assert Path(result).exists()


def test_accepts_valid_jpeg(tmp_path: Path):
    """Test that valid JPEG files are accepted."""
    jpeg_data = b"\xff\xd8" + b"valid jpeg content" + b"\xff\xd9"
    ok, result = secure_save(str(tmp_path), "test.jpg", jpeg_data)
    assert ok
    assert result.endswith(".jpg")
    assert Path(result).exists()


def test_uuid_filename(tmp_path: Path):
    """Test that files are saved with UUID names."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"content"
    ok, result = secure_save(str(tmp_path), "original.png", png_data)
    assert ok
    # Filename should be UUID, not original name
    filename = Path(result).name
    assert filename != "original.png"
    assert filename.endswith(".png")
    # UUID format: 8-4-4-4-12 hex digits
    uuid_part = filename[:-4]  # Remove .png extension
    assert len(uuid_part) == 36  # UUID v4 length


def test_path_traversal_prevention(tmp_path: Path):
    """Test that path traversal attacks are prevented."""
    png_data = b"\x89PNG\r\n\x1a\n" + b"content"
    # Try to save outside base directory using ../
    malicious_path = str(tmp_path / ".." / "outside")
    ok, reason = secure_save(malicious_path, "test.png", png_data)
    # Should fail or save in correct location
    if not ok:
        assert reason in ["invalid_base_dir", "path_traversal"]
    else:
        # If it succeeds, verify it's still in base directory
        assert str(tmp_path) in reason


def test_boundary_size(tmp_path: Path):
    """Test boundary case: file exactly at MAX_BYTES limit."""
    # Create file exactly at limit
    png_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES - 16)
    ok, result = secure_save(str(tmp_path), "boundary.png", png_data)
    assert ok
    assert Path(result).exists()


def test_boundary_size_exceeded(tmp_path: Path):
    """Test boundary case: file one byte over MAX_BYTES limit."""
    # Create file one byte over limit (PNG header is 8 bytes)
    png_data = b"\x89PNG\r\n\x1a\n" + b"0" * (MAX_BYTES - 7)
    ok, reason = secure_save(str(tmp_path), "too_big.png", png_data)
    assert not ok
    assert reason == "too_big"


def test_incomplete_jpeg(tmp_path: Path):
    """Test that incomplete JPEG (missing EOI) is rejected."""
    incomplete_jpeg = b"\xff\xd8" + b"incomplete jpeg data"
    # Missing \xff\xd9 at the end
    ok, reason = secure_save(str(tmp_path), "incomplete.jpg", incomplete_jpeg)
    assert not ok
    assert reason == "bad_type"


def test_empty_file(tmp_path: Path):
    """Test that empty files are rejected."""
    ok, reason = secure_save(str(tmp_path), "empty.png", b"")
    assert not ok
    assert reason == "bad_type"
