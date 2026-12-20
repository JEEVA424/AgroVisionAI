"""Automated unit tests for binary Leaf vs Non-Leaf image screening.

Uses mocked screening models so tests run fast without loading neural network
weights or modifying the existing 15-class disease classifier.
"""

from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

import numpy as np
from PIL import Image

from src.utils.image_validator import validate_leaf_content
from src.utils.leaf_validator import LeafScreeningValidator
from src.utils.translations import get_text


def _make_image_bytes(fmt: str = "JPEG", size=(64, 48)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, color=(34, 139, 34)).save(buf, format=fmt)
    return buf.getvalue()


def _make_mock_validator(non_leaf_prob: float, leaf_threshold: float = 0.80, non_leaf_threshold: float = 0.80):
    mock_model = MagicMock()
    mock_model.predict.return_value = np.array([[non_leaf_prob]], dtype=np.float32)
    return LeafScreeningValidator(
        leaf_threshold=leaf_threshold,
        non_leaf_threshold=non_leaf_threshold,
        model=mock_model,
        class_names=["leaf", "non_leaf"],
    )


class TestLeafScreeningValidator(unittest.TestCase):
    def test_valid_leaf_image_accepted(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.05)  # leaf_prob = 0.95 >= 0.80
        res = validate_leaf_content(_make_image_bytes("JPEG"), "leaf.jpg", leaf_validator=validator)
        self.assertTrue(res["is_valid"])
        self.assertEqual(res["stage"], "passed")
        self.assertEqual(res["status"], "leaf")
        self.assertIsNone(res["error_key"])
        self.assertAlmostEqual(res["screening"]["leaf_probability"], 0.95, places=4)
        self.assertAlmostEqual(res["screening"]["non_leaf_probability"], 0.05, places=4)

    def test_non_leaf_image_rejected(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.92)  # non_leaf_prob = 0.92 >= 0.80
        res = validate_leaf_content(_make_image_bytes("PNG"), "car.png", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "screening")
        self.assertEqual(res["status"], "non_leaf")
        self.assertEqual(res["error_key"], "error_non_leaf_image")

        # Verify English and Tamil messages match expected wording
        self.assertIn("Invalid image", get_text("error_non_leaf_image", "English"))
        self.assertIn("தவறான படம்", get_text("error_non_leaf_image", "தமிழ்"))

    def test_uncertain_prediction_flagged(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.45)  # leaf=0.55, non_leaf=0.45
        res = validate_leaf_content(_make_image_bytes("JPEG"), "blurry.jpg", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "screening")
        self.assertEqual(res["status"], "uncertain")
        self.assertEqual(res["error_key"], "warning_uncertain_leaf")

        self.assertIn("Uncertain", get_text("warning_uncertain_leaf", "English"))
        self.assertIn("நிச்சயமற்ற", get_text("warning_uncertain_leaf", "தமிழ்"))

    def test_threshold_boundaries(self) -> None:
        v = _make_mock_validator(non_leaf_prob=0.20)
        self.assertEqual(v.classify_probabilities(0.80, 0.20), "leaf")
        self.assertEqual(v.classify_probabilities(0.799, 0.201), "uncertain")
        self.assertEqual(v.classify_probabilities(0.20, 0.80), "non_leaf")
        self.assertEqual(v.classify_probabilities(0.201, 0.799), "uncertain")

    def test_corrupted_image_rejected_before_screening(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.01)
        res = validate_leaf_content(b"corrupted-not-an-image", "broken.jpg", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "file")
        self.assertEqual(res["error_key"], "error_corrupted_image")
        validator._model.predict.assert_not_called()

    def test_invalid_extension_rejected_before_screening(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.01)
        res = validate_leaf_content(_make_image_bytes("JPEG"), "doc.txt", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "file")
        self.assertEqual(res["error_key"], "error_invalid_extension")
        validator._model.predict.assert_not_called()

    def test_oversized_upload_rejected_before_screening(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.01)
        res = validate_leaf_content(
            _make_image_bytes("JPEG"),
            "huge.jpg",
            leaf_validator=validator,
            max_size_bytes=50,
        )
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "file")
        self.assertEqual(res["error_key"], "error_file_too_large")
        validator._model.predict.assert_not_called()

    def test_missing_screening_model_handled_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_path = Path(tmpdir) / "does_not_exist.keras"
            validator = LeafScreeningValidator(model_path=missing_path)
            self.assertFalse(validator.is_available)
            self.assertIsNotNone(validator.load_error)

            res = validator.predict(BytesIO(_make_image_bytes("JPEG")))
            self.assertEqual(res["status"], "error")
            self.assertIsNone(res["leaf_probability"])
            self.assertIsNone(res["non_leaf_probability"])

    def test_none_validator_returns_unavailable_error(self) -> None:
        res = validate_leaf_content(_make_image_bytes("JPEG"), "leaf.jpg", leaf_validator=None)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "screening")
        self.assertEqual(res["error_key"], "error_screening_unavailable")

    def test_screening_inference_failure_handled_safely(self) -> None:
        mock_model = MagicMock()
        mock_model.predict.side_effect = RuntimeError("mock GPU/CPU error")
        validator = LeafScreeningValidator(model=mock_model, class_names=["leaf", "non_leaf"])

        res = validate_leaf_content(_make_image_bytes("JPEG"), "leaf.jpg", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["stage"], "screening")
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error_key"], "error_screening_failed")
        self.assertIn("mock GPU/CPU error", res["screening"]["error"])

    def test_preprocessing_shape_and_range(self) -> None:
        validator = _make_mock_validator(non_leaf_prob=0.1)
        tensor = validator._preprocess(BytesIO(_make_image_bytes("JPEG", size=(300, 200))))
        self.assertEqual(tensor.shape, (1, 224, 224, 3))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertGreaterEqual(float(tensor.min()), -1.0)
        self.assertLessEqual(float(tensor.max()), 1.0)

    def test_rejected_image_never_reaches_disease_classifier(self) -> None:
        disease_classifier = MagicMock()
        file_bytes = _make_image_bytes("JPEG")

        for prob in (0.95, 0.50):  # non_leaf and uncertain
            validator = _make_mock_validator(non_leaf_prob=prob)
            result = validate_leaf_content(file_bytes, "upload.jpg", leaf_validator=validator)
            if result["is_valid"]:
                disease_classifier.predict(BytesIO(file_bytes))

        disease_classifier.predict.assert_not_called()

        # Confirm accepted leaf DOES reach the classifier
        leaf_validator = _make_mock_validator(non_leaf_prob=0.02)
        leaf_result = validate_leaf_content(file_bytes, "leaf.jpg", leaf_validator=leaf_validator)
        if leaf_result["is_valid"]:
            disease_classifier.predict(BytesIO(file_bytes))

        disease_classifier.predict.assert_called_once()


if __name__ == "__main__":
    unittest.main()
