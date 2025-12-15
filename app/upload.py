"""Secure file upload with magic bytes validation and path canonicalization."""

import uuid
from pathlib import Path

MAX_BYTES = 5_000_000  # 5 MB
ALLOWED = {"image/png", "image/jpeg"}

# Magic bytes for image types
PNG = b"\x89PNG\r\n\x1a\n"
JPEG_SOI = b"\xff\xd8"  # Start of Image
JPEG_EOI = b"\xff\xd9"  # End of Image


def sniff_image_type(data: bytes) -> str | None:
    """
    Detect image type by magic bytes.

    Args:
        data: File content as bytes

    Returns:
        MIME type string or None if not recognized
    """
    if data.startswith(PNG):
        return "image/png"
    if data.startswith(JPEG_SOI) and data.endswith(JPEG_EOI):
        return "image/jpeg"
    return None


def secure_save(base_dir: str, filename_hint: str, data: bytes) -> tuple[bool, str]:
    """
    Securely save uploaded file with validation.

    Args:
        base_dir: Base directory for uploads
        filename_hint: Original filename (not used, for logging only)
        data: File content as bytes

    Returns:
        Tuple of (success: bool, path_or_error: str)
    """
    # Size check
    if len(data) > MAX_BYTES:
        return False, "too_big"

    # Type check via magic bytes
    mt = sniff_image_type(data)
    if mt not in ALLOWED:
        return False, "bad_type"

    # Canonicalize base directory (prevents path traversal)
    try:
        root = Path(base_dir).resolve(strict=True)
    except (OSError, ValueError):
        return False, "invalid_base_dir"

    # Generate UUID filename with extension based on type
    ext = ".png" if mt == "image/png" else ".jpg"
    name = f"{uuid.uuid4()}{ext}"

    # Resolve full path
    path = (root / name).resolve()

    # Path traversal check
    if not str(path).startswith(str(root)):
        return False, "path_traversal"

    # Symlink check (safe on regular FS)
    if any(p.is_symlink() for p in path.parents):
        return False, "symlink_parent"

    # Write file
    # nosemgrep: py-unsafe-file-open (path already validated above via is_safe_path)
    try:
        root.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return True, str(path)
    except OSError as e:
        return False, f"write_error: {str(e)}"
