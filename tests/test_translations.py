"""Automated tests for centralized English and Tamil translations."""

import json
import re
import unittest
from pathlib import Path

from src.utils.disease_info import get_disease_info
from src.utils.translations import (
    DISEASE_INFO_TA,
    UI_TRANSLATIONS,
    UNKNOWN_DISEASE_INFO_TA,
    get_display_label,
    get_supported_languages,
    get_text,
    localize_disease_info,
)

CLASS_NAMES_PATH = Path(__file__).resolve().parents[1] / "models" / "class_names.json"


class TestTranslations(unittest.TestCase):
    def setUp(self) -> None:
        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as fh:
            self.model_classes = json.load(fh)

    def test_supported_languages(self) -> None:
        langs = get_supported_languages()
        self.assertIn("English", langs)
        self.assertIn("தமிழ்", langs)

    def test_ui_keys_and_placeholders_match(self) -> None:
        en_keys = set(UI_TRANSLATIONS["English"].keys())
        ta_keys = set(UI_TRANSLATIONS["தமிழ்"].keys())
        self.assertEqual(en_keys, ta_keys)

        placeholder_re = re.compile(r"\{([^}:]+)")
        for key in en_keys:
            en_ph = set(placeholder_re.findall(UI_TRANSLATIONS["English"][key]))
            ta_ph = set(placeholder_re.findall(UI_TRANSLATIONS["தமிழ்"][key]))
            self.assertEqual(en_ph, ta_ph, f"Placeholder mismatch for key '{key}'")

    def test_all_15_classes_have_tamil_translations(self) -> None:
        self.assertEqual(set(self.model_classes), set(DISEASE_INFO_TA.keys()))
        required = {"crop", "disease", "symptoms", "causes", "prevention", "recommendations"}
        for cls_name in self.model_classes:
            entry = DISEASE_INFO_TA[cls_name]
            self.assertTrue(required.issubset(entry.keys()))
            self.assertTrue(entry["crop"].strip())
            self.assertTrue(entry["disease"].strip())
            for list_key in ("symptoms", "causes", "prevention", "recommendations"):
                self.assertGreater(len(entry[list_key]), 0)

    def test_localize_disease_info_and_fallback(self) -> None:
        en_base = get_disease_info("Tomato_Early_blight")
        ta_loc = localize_disease_info("Tomato_Early_blight", en_base, "தமிழ்")
        self.assertEqual(ta_loc["crop"], "தக்காளி")
        self.assertEqual(ta_loc["healthy"], en_base["healthy"])
        self.assertTrue(ta_loc["is_known"])

        label = get_display_label("Tomato_Early_blight", en_base, "தமிழ்")
        self.assertIn("தக்காளி", label)

        unk_base = get_disease_info("Fake_Unknown_Class")
        unk_ta = localize_disease_info("Fake_Unknown_Class", unk_base, "தமிழ்")
        self.assertFalse(unk_ta["is_known"])
        self.assertEqual(unk_ta["crop"], UNKNOWN_DISEASE_INFO_TA["crop"])

    def test_get_text_formatting_and_fallback(self) -> None:
        self.assertIn("AgroVision AI", get_text("welcome_title", "English", app_name="AgroVision AI"))
        self.assertIn("AgroVision AI", get_text("welcome_title", "தமிழ்", app_name="AgroVision AI"))
        self.assertEqual(get_text("nonexistent_key_xyz", "English"), "nonexistent_key_xyz")


if __name__ == "__main__":
    unittest.main()
