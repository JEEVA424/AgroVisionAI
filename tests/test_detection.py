"""Automated tests for detection helpers, Top-3 sorting, and confidence tiers."""

import unittest

from src.components.detection import (
    TEXT_COLOR,
    build_top_predictions,
    build_top_predictions_chart,
    get_confidence_tier,
)
from src.components.dashboard import (
    build_crop_distribution_chart,
    build_disease_distribution_chart,
    build_health_status_chart,
    build_scan_activity_chart,
    compute_dashboard_metrics,
    filter_scans,
)
from datetime import date


class TestDetectionAndDashboard(unittest.TestCase):
    def test_confidence_tiers(self) -> None:
        self.assertEqual(get_confidence_tier(95.0), "high")
        self.assertEqual(get_confidence_tier(80.0), "high")
        self.assertEqual(get_confidence_tier(79.99), "medium")
        self.assertEqual(get_confidence_tier(55.0), "medium")
        self.assertEqual(get_confidence_tier(54.99), "low")
        self.assertEqual(get_confidence_tier(0.0), "low")

    def test_top3_predictions_sorted_descending(self) -> None:
        classes = [
            "Tomato_Early_blight",
            "Tomato_healthy",
            "Potato___Late_blight",
            "Pepper__bell___healthy",
        ]
        probs = [0.12, 0.72, 0.15, 0.01]
        top3 = build_top_predictions(probs, classes, top_k=3)
        self.assertEqual([t["rank"] for t in top3], [1, 2, 3])
        self.assertEqual(
            [t["class_name"] for t in top3],
            ["Tomato_healthy", "Potato___Late_blight", "Tomato_Early_blight"],
        )
        self.assertAlmostEqual(top3[0]["score"], 72.0, places=4)
        self.assertEqual(build_top_predictions([], classes), [])
        self.assertEqual(build_top_predictions(probs, classes[:2]), [])

    def test_top3_chart_english_and_tamil(self) -> None:
        top3 = [
            {"rank": 1, "class_name": "Tomato_Early_blight", "score": 85.0},
            {"rank": 2, "class_name": "Tomato__Target_Spot", "score": 10.0},
            {"rank": 3, "class_name": "Potato___Early_blight", "score": 5.0},
        ]
        for lang in ("English", "தமிழ்"):
            fig = build_top_predictions_chart(top3, lang)
            self.assertEqual(fig.layout.paper_bgcolor, "#ffffff")
            self.assertEqual(fig.layout.title.font.color, TEXT_COLOR)
            self.assertEqual(len(fig.data[0].x), 3)

    def test_dashboard_filters_and_charts(self) -> None:
        sample = [
            {"id": 1, "class_name": "Tomato_Early_blight", "crop_name": "Tomato", "disease_name": "Early Blight", "confidence": 90.0, "healthy": False, "scan_time": "2026-12-18 10:00:00"},
            {"id": 2, "class_name": "Tomato_healthy", "crop_name": "Tomato", "disease_name": "Healthy", "confidence": 96.0, "healthy": True, "scan_time": "2026-12-19 11:00:00"},
            {"id": 3, "class_name": "Potato___Late_blight", "crop_name": "Potato", "disease_name": "Late Blight", "confidence": 84.0, "healthy": False, "scan_time": "2026-12-19 12:00:00"},
        ]
        metrics = compute_dashboard_metrics(sample)
        self.assertEqual(metrics["total_scans"], 3)
        self.assertEqual(metrics["healthy_scans"], 1)
        self.assertEqual(metrics["diseased_scans"], 2)
        self.assertAlmostEqual(metrics["average_confidence"], 90.0, places=4)

        self.assertEqual(len(filter_scans(sample, crop_filter="Tomato")), 2)
        self.assertEqual(len(filter_scans(sample, status_filter="HEALTHY")), 1)
        self.assertEqual(len(filter_scans(sample, status_filter="DISEASED")), 2)
        self.assertEqual(len(filter_scans(sample, date_range=(date(2026, 12, 19), date(2026, 12, 19)))), 2)

        for lang in ("English", "தமிழ்"):
            for builder in (
                build_disease_distribution_chart,
                build_crop_distribution_chart,
                build_health_status_chart,
                build_scan_activity_chart,
            ):
                fig = builder(sample, lang)
                self.assertEqual(fig.layout.paper_bgcolor, "#ffffff")
                self.assertGreater(len(fig.data), 0)


if __name__ == "__main__":
    unittest.main()
