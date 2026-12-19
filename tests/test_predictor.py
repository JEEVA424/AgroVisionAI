"""Automated tests for AgroVisionPredictor model loading and inference."""

from io import BytesIO
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

BASE_DIR = Path(__file__).resolve().parents[1]
VAL_DIR = BASE_DIR / "data" / "processed" / "validation"


def _find_sample_image() -> Path | None:
    if not VAL_DIR.exists():
        return None
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.JPG"):
        matches = list(VAL_DIR.rglob(ext))
        if matches:
            return matches[0]
    return None


class TestPredictor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from src.utils.predictor import AgroVisionPredictor

        cls.predictor = AgroVisionPredictor()

    def test_model_input_and_output_shapes(self) -> None:
        self.assertEqual(tuple(self.predictor.model.input_shape[1:]), (224, 224, 3))
        self.assertEqual(self.predictor.model.output_shape[-1], 15)
        self.assertEqual(len(self.predictor.class_names), 15)

    def test_prediction_output_valid_on_synthetic_image(self) -> None:
        buf = BytesIO()
        Image.new("RGB", (300, 300), color=(40, 140, 50)).save(buf, format="JPEG")
        buf.seek(0)
        result = self.predictor.predict(buf)

        self.assertIn(result["class_name"], self.predictor.class_names)
        self.assertIsInstance(result["confidence"], float)
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 1.0)
        preds = np.array(result["all_predictions"], dtype=np.float64)
        self.assertEqual(preds.shape, (15,))
        self.assertTrue(np.isfinite(preds).all())
        self.assertAlmostEqual(float(preds.sum()), 1.0, places=4)

    def test_prediction_on_real_validation_image(self) -> None:
        sample = _find_sample_image()
        if sample is None:
            self.skipTest("No validation image found under data/processed/validation")
        result = self.predictor.predict(sample)
        self.assertIn(result["class_name"], self.predictor.class_names)
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 1.0)


if __name__ == "__main__":
    unittest.main()
