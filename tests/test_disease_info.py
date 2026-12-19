"""Automated tests for the 15-class disease information database."""

import json
import unittest
from pathlib import Path

from src.utils.disease_info import (
    DISEASE_INFO,
    get_all_class_names,
    get_disease_info,
    is_healthy_class,
)

CLASS_NAMES_PATH = Path(__file__).resolve().parents[1] / "models" / "class_names.json"


class TestDiseaseInfo(unittest.TestCase):
    def setUp(self) -> None:
        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as fh:
            self.model_classes = json.load(fh)

    def test_all_15_model_classes_covered_exactly(self) -> None:
        self.assertEqual(len(self.model_classes), 15)
        self.assertEqual(set(self.model_classes), set(DISEASE_INFO.keys()))
        self.assertEqual(set(self.model_classes), set(get_all_class_names()))

    def test_required_fields_present_and_non_empty(self) -> None:
        required_keys = {
            "crop",
            "disease",
            "healthy",
            "symptoms",
            "causes",
            "prevention",
            "recommendations",
            "is_known",
        }
        for cls_name in self.model_classes:
            info = get_disease_info(cls_name)
            self.assertTrue(required_keys.issubset(info.keys()), f"Missing keys for {cls_name}")
            self.assertTrue(info["is_known"])
            self.assertIsInstance(info["healthy"], bool)
            self.assertTrue(info["crop"].strip())
            self.assertTrue(info["disease"].strip())
            for list_key in ("symptoms", "causes", "prevention", "recommendations"):
                self.assertIsInstance(info[list_key], list)
                self.assertGreater(len(info[list_key]), 0, f"Empty {list_key} for {cls_name}")

    def test_unknown_class_returns_safe_fallback(self) -> None:
        info = get_disease_info("Unknown___NonExistent_Disease")
        self.assertFalse(info["is_known"])
        self.assertFalse(info["healthy"])
        self.assertEqual(info["crop"], "Unknown Crop")
        self.assertGreater(len(info["recommendations"]), 0)

    def test_healthy_class_detection(self) -> None:
        healthy_classes = [c for c in self.model_classes if is_healthy_class(c)]
        self.assertEqual(
            set(healthy_classes),
            {"Pepper__bell___healthy", "Potato___healthy", "Tomato_healthy"},
        )
        self.assertFalse(is_healthy_class("Tomato_Early_blight"))
        self.assertTrue(is_healthy_class("Custom_healthy_leaf"))


if __name__ == "__main__":
    unittest.main()
