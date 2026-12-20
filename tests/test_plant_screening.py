"""Automated tests for 3-class plant screening and binary backup compatibility.

All screening models are mocked so tests run fast and deterministically without
retraining or modifying ``models/agrovision_best.keras`` or ``leaf_screening_model.keras``.
"""

from io import BytesIO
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


def _make_3class_mock(p_leaf_only: float, p_whole_plant: float, p_non_plant: float):
    mock_model = MagicMock()
    mock_model.predict.return_value = np.array(
        [[p_leaf_only, p_whole_plant, p_non_plant]], dtype=np.float32
    )
    return LeafScreeningValidator(
        leaf_threshold=0.80,
        whole_plant_threshold=0.80,
        non_leaf_threshold=0.80,
        model=mock_model,
        class_names=["leaf_only", "whole_plant", "non_plant"],
    )


class TestPlantScreening3Class(unittest.TestCase):
    def test_single_leaf_classes_accepted(self) -> None:
        # Individual tomato, potato, pepper leaf close-ups
        for fname in ("tomato_leaf.jpg", "potato_leaf.jpg", "pepper_leaf.png"):
            validator = _make_3class_mock(0.94, 0.04, 0.02)
            res = validate_leaf_content(_make_image_bytes("PNG" if fname.endswith(".png") else "JPEG"), fname, leaf_validator=validator)
            self.assertTrue(res["is_valid"])
            self.assertEqual(res["status"], "leaf_only")
            self.assertEqual(res["screening"]["model_mode"], "3class")

    def test_whole_plant_images_accepted_with_guidance(self) -> None:
        # Whole tomato plant, whole potato plant, multiple leaves with stems, plant with fruits
        for fname in (
            "whole_tomato_plant.jpg",
            "whole_potato_plant.jpg",
            "leaves_with_stems.jpg",
            "tomato_plant_with_fruits.jpg",
        ):
            validator = _make_3class_mock(0.08, 0.88, 0.04)
            res = validate_leaf_content(_make_image_bytes(), fname, leaf_validator=validator)
            self.assertTrue(res["is_valid"])
            self.assertEqual(res["status"], "whole_plant")
            self.assertEqual(res["error_key"], "info_whole_plant_detected")
            self.assertAlmostEqual(res["screening"]["probabilities"]["whole_plant"], 0.88, places=4)

        # Verify exact requested English & Tamil guidance strings
        self.assertEqual(
            get_text("info_whole_plant_detected", "English"),
            "Plant image detected. For more accurate disease identification, upload a clear close-up image of an affected leaf.",
        )
        self.assertEqual(
            get_text("info_whole_plant_detected", "தமிழ்"),
            "தாவரப் படம் கண்டறியப்பட்டது. துல்லியமான நோய் கண்டறிதலுக்கு பாதிக்கப்பட்ட இலையின் தெளிவான நெருக்கமான படத்தைப் பதிவேற்றவும்.",
        )

    def test_non_plant_categories_rejected(self) -> None:
        for fname in (
            "certificate.jpg",
            "human_portrait.jpg",
            "animal_dog.jpg",
            "building.jpg",
            "vehicle_car.jpg",
            "everyday_object.jpg",
        ):
            validator = _make_3class_mock(0.02, 0.03, 0.95)
            res = validate_leaf_content(_make_image_bytes(), fname, leaf_validator=validator)
            self.assertFalse(res["is_valid"])
            self.assertEqual(res["status"], "non_plant")
            self.assertEqual(res["error_key"], "error_non_leaf_image")

    def test_uncertain_3class_prediction_flagged(self) -> None:
        validator = _make_3class_mock(0.30, 0.45, 0.25)
        res = validate_leaf_content(_make_image_bytes(), "ambiguous.jpg", leaf_validator=validator)
        self.assertFalse(res["is_valid"])
        self.assertEqual(res["status"], "uncertain")
        self.assertEqual(res["error_key"], "warning_uncertain_leaf")

    def test_rejected_and_uncertain_never_reach_disease_classifier(self) -> None:
        disease_classifier = MagicMock()
        file_bytes = _make_image_bytes()

        for probs in ((0.01, 0.04, 0.95), (0.35, 0.40, 0.25)):
            validator = _make_3class_mock(*probs)
            res = validate_leaf_content(file_bytes, "upload.jpg", leaf_validator=validator)
            if res["is_valid"]:
                disease_classifier.predict(BytesIO(file_bytes))

        disease_classifier.predict.assert_not_called()

    def test_binary_backup_model_still_compatible(self) -> None:
        mock_model = MagicMock()
        mock_model.predict.return_value = np.array([[0.05]], dtype=np.float32)
        validator = LeafScreeningValidator(model=mock_model, class_names=["leaf", "non_leaf"])
        res = validator.predict(BytesIO(_make_image_bytes()))
        self.assertEqual(res["model_mode"], "binary")
        self.assertEqual(res["status"], "leaf")
        self.assertAlmostEqual(res["leaf_probability"], 0.95, places=4)


if __name__ == "__main__":
    unittest.main()
