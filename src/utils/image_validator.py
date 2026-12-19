"""Image upload validation helpers for AgroVision AI."""

from io import BytesIO
from pathlib import Path
from typing import Dict, Optional, Tuple

from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")
ALLOWED_PIL_FORMATS = {"JPEG", "PNG"}
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def validate_uploaded_image(
    file_bytes: bytes,
    filename: str = "",
    max_size_bytes: int = MAX_FILE_SIZE_BYTES,
) -> Tuple[bool, Optional[str], Optional[Dict]]:
    """Validate an uploaded image file before sending it to the AI model.

    Returns ``(is_valid, error_key, metadata)`` where ``error_key`` maps to
    a localized message in ``src.utils.translations``.
    """
    if not file_bytes or len(file_bytes) == 0:
        return False, "error_empty_file", None

    if filename:
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            return False, "error_invalid_extension", None

    if len(file_bytes) > max_size_bytes:
        return False, "error_file_too_large", None

    try:
        # First pass: verify image structure
        with Image.open(BytesIO(file_bytes)) as img:
            img_format = (img.format or "").upper()
            img.verify()

        if img_format not in ALLOWED_PIL_FORMATS:
            return False, "error_invalid_format", None

        # Second pass: decode pixels completely to catch truncated/corrupted files
        with Image.open(BytesIO(file_bytes)) as img:
            img.load()
            width, height = img.size

        if width <= 0 or height <= 0:
            return False, "error_corrupted_image", None

    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        return False, "error_corrupted_image", None

    metadata = {
        "width": int(width),
        "height": int(height),
        "format": img_format,
        "size_kb": round(len(file_bytes) / 1024.0, 1),
    }
    return True, None, metadata
