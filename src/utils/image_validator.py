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


def validate_leaf_content(
    file_bytes: bytes,
    filename: str = "",
    leaf_validator=None,
    max_size_bytes: int = MAX_FILE_SIZE_BYTES,
) -> Dict:
    """Run two-stage upload validation: file checks followed by leaf screening.

    Returns a dictionary with:
    - ``is_valid``: True only if file checks pass AND image is screened as ``'leaf'``
    - ``stage``: ``'file'`` | ``'screening'`` | ``'passed'``
    - ``status``: ``'invalid_file'`` | ``'leaf'`` | ``'non_leaf'`` | ``'uncertain'`` | ``'error'``
    - ``error_key``: localization key for UI error/warning messages
    - ``metadata``: image metadata dict (width, height, format, size_kb)
    - ``screening``: raw screening result dict (probabilities, error)
    """
    file_ok, error_key, metadata = validate_uploaded_image(
        file_bytes=file_bytes,
        filename=filename,
        max_size_bytes=max_size_bytes,
    )
    if not file_ok:
        return {
            "is_valid": False,
            "stage": "file",
            "status": "invalid_file",
            "error_key": error_key,
            "metadata": None,
            "screening": None,
        }

    if leaf_validator is None:
        return {
            "is_valid": False,
            "stage": "screening",
            "status": "error",
            "error_key": "error_screening_unavailable",
            "metadata": metadata,
            "screening": {
                "status": "error",
                "leaf_probability": None,
                "non_leaf_probability": None,
                "error": "Leaf screening validator was not provided.",
            },
        }

    screening = leaf_validator.predict(BytesIO(file_bytes))
    status = screening.get("status", "error")

    if status in ("leaf", "leaf_only", "whole_plant"):
        return {
            "is_valid": True,
            "stage": "passed",
            "status": status,
            "error_key": "info_whole_plant_detected" if status == "whole_plant" else None,
            "metadata": metadata,
            "screening": screening,
        }

    if status in ("non_leaf", "non_plant"):
        err = "error_non_leaf_image"
    elif status == "uncertain":
        err = "warning_uncertain_leaf"
    else:
        err = "error_screening_failed"

    return {
        "is_valid": False,
        "stage": "screening",
        "status": status,
        "error_key": err,
        "metadata": metadata,
        "screening": screening,
    }
