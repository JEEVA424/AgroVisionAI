"""Automated tests for uploaded image validation."""

from io import BytesIO
import unittest

from PIL import Image

from src.utils.image_validator import validate_uploaded_image


def _make_image_bytes(fmt: str, size=(64, 48)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, color=(34, 139, 34)).save(buf, format=fmt)
    return buf.getvalue()


class TestImageValidator(unittest.TestCase):
    def test_valid_jpeg(self) -> None:
        ok, err, meta = validate_uploaded_image(_make_image_bytes("JPEG"), "leaf.jpg")
        self.assertTrue(ok)
        self.assertIsNone(err)
        self.assertEqual(meta["format"], "JPEG")
        self.assertEqual(meta["width"], 64)
        self.assertEqual(meta["height"], 48)

    def test_valid_png(self) -> None:
        ok, err, meta = validate_uploaded_image(_make_image_bytes("PNG"), "leaf.PNG")
        self.assertTrue(ok)
        self.assertIsNone(err)
        self.assertEqual(meta["format"], "PNG")

    def test_empty_file_rejected(self) -> None:
        ok, err, meta = validate_uploaded_image(b"", "empty.jpg")
        self.assertFalse(ok)
        self.assertEqual(err, "error_empty_file")
        self.assertIsNone(meta)

    def test_invalid_extension_rejected(self) -> None:
        ok, err, _ = validate_uploaded_image(_make_image_bytes("JPEG"), "notes.txt")
        self.assertFalse(ok)
        self.assertEqual(err, "error_invalid_extension")

    def test_invalid_format_rejected(self) -> None:
        ok, err, _ = validate_uploaded_image(_make_image_bytes("GIF"), "anim.png")
        self.assertFalse(ok)
        self.assertEqual(err, "error_invalid_format")

    def test_corrupted_bytes_rejected(self) -> None:
        ok, err, _ = validate_uploaded_image(b"not-a-valid-image", "broken.jpg")
        self.assertFalse(ok)
        self.assertEqual(err, "error_corrupted_image")

    def test_oversized_file_rejected(self) -> None:
        ok, err, _ = validate_uploaded_image(_make_image_bytes("JPEG"), "huge.jpg", max_size_bytes=50)
        self.assertFalse(ok)
        self.assertEqual(err, "error_file_too_large")


if __name__ == "__main__":
    unittest.main()
