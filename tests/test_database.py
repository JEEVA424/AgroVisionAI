"""Automated tests for SQLite scan history database (uses temporary DB only)."""

import shutil
import tempfile
import unittest
from pathlib import Path

from src.utils.database import (
    clear_scan_history,
    delete_scan,
    get_all_scans,
    get_scan_by_id,
    get_scan_statistics,
    initialize_database,
    save_scan,
)


class TestDatabase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_agrovision.db"

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialize_database_creates_file(self) -> None:
        created = initialize_database(self.db_path)
        self.assertTrue(created.exists())
        self.assertEqual(get_all_scans(db_path=self.db_path), [])

    def test_save_and_retrieve_scans(self) -> None:
        id1 = save_scan(
            "Tomato_Early_blight", "Tomato", "Early Blight", 91.25, False,
            scan_time="2026-12-19 10:00:00", db_path=self.db_path,
        )
        id2 = save_scan(
            "Tomato_healthy", "Tomato", "Healthy", 98.5, True,
            scan_time="2026-12-19 10:05:00", db_path=self.db_path,
        )

        all_scans = get_all_scans(db_path=self.db_path)
        self.assertEqual([s["id"] for s in all_scans], [id2, id1])

        record = get_scan_by_id(id1, db_path=self.db_path)
        self.assertIsNotNone(record)
        self.assertEqual(record["class_name"], "Tomato_Early_blight")
        self.assertEqual(record["crop_name"], "Tomato")
        self.assertEqual(record["disease_name"], "Early Blight")
        self.assertAlmostEqual(record["confidence"], 91.25, places=4)
        self.assertFalse(record["healthy"])
        self.assertIsNone(get_scan_by_id(999999, db_path=self.db_path))

    def test_delete_and_clear_scans(self) -> None:
        id1 = save_scan("Potato___healthy", "Potato", "Healthy", 95.0, True, db_path=self.db_path)
        id2 = save_scan("Potato___Late_blight", "Potato", "Late Blight", 83.0, False, db_path=self.db_path)

        self.assertTrue(delete_scan(id1, db_path=self.db_path))
        self.assertFalse(delete_scan(id1, db_path=self.db_path))
        self.assertEqual([s["id"] for s in get_all_scans(db_path=self.db_path)], [id2])

        removed = clear_scan_history(db_path=self.db_path)
        self.assertEqual(removed, 1)
        self.assertEqual(get_all_scans(db_path=self.db_path), [])

    def test_statistics_calculation_and_persistence(self) -> None:
        save_scan("Tomato_Early_blight", "Tomato", "Early Blight", 90.0, False, db_path=self.db_path)
        save_scan("Tomato_healthy", "Tomato", "Healthy", 96.0, True, db_path=self.db_path)
        save_scan("Potato___Late_blight", "Potato", "Late Blight", 84.0, False, db_path=self.db_path)

        # Re-initialize against existing file to confirm persistence
        initialize_database(self.db_path)
        stats = get_scan_statistics(db_path=self.db_path)

        self.assertEqual(stats["total_scans"], 3)
        self.assertEqual(stats["healthy_scans"], 1)
        self.assertEqual(stats["diseased_scans"], 2)
        self.assertAlmostEqual(stats["average_confidence"], 90.0, places=4)
        self.assertEqual(stats["crop_counts"], {"Tomato": 2, "Potato": 1})
        self.assertEqual(len(stats["disease_counts"]), 3)


if __name__ == "__main__":
    unittest.main()
