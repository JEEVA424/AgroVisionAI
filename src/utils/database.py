"""Persistent SQLite storage for AgroVision AI scan history.

Uses the database location configured in ``config.DATABASE_PATH`` by default.
All SQL queries are parameterized, and each function opens and closes its own
short-lived connection so it works safely with Streamlit reruns.
"""

from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
from typing import Dict, List, Optional, Union

from config import DATABASE_PATH

PathLike = Union[str, Path]


def _get_connection(db_path: PathLike = DATABASE_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row: sqlite3.Row) -> Dict:
    healthy_bool = bool(row["healthy"])
    return {
        "id": int(row["id"]),
        "class_name": row["class_name"],
        "crop_name": row["crop_name"],
        "disease_name": row["disease_name"],
        "confidence": float(row["confidence"]),
        "healthy": healthy_bool,
        "status": "Healthy" if healthy_bool else "Diseased",
        "scan_time": row["scan_time"],
        # Alias for backward-compatibility with existing UI dictionaries
        "time": row["scan_time"],
    }


def initialize_database(db_path: PathLike = DATABASE_PATH) -> Path:
    """Create the database directory and ``scans`` table if they do not exist."""
    path = Path(db_path)
    with closing(_get_connection(path)) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    class_name TEXT NOT NULL,
                    crop_name TEXT NOT NULL,
                    disease_name TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    healthy INTEGER NOT NULL,
                    scan_time TEXT NOT NULL
                )
                """
            )
    return path


def save_scan(
    class_name: str,
    crop_name: str,
    disease_name: str,
    confidence: float,
    healthy: bool,
    scan_time: Optional[str] = None,
    db_path: PathLike = DATABASE_PATH,
) -> int:
    """Persist a completed scan and return its unique scan ID."""
    initialize_database(db_path)
    timestamp = scan_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    confidence_value = float(confidence)
    healthy_int = 1 if healthy else 0

    with closing(_get_connection(db_path)) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO scans (
                    class_name,
                    crop_name,
                    disease_name,
                    confidence,
                    healthy,
                    scan_time
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    class_name,
                    crop_name,
                    disease_name,
                    confidence_value,
                    healthy_int,
                    timestamp,
                ),
            )
            return int(cursor.lastrowid)


def get_all_scans(
    limit: Optional[int] = None,
    db_path: PathLike = DATABASE_PATH,
) -> List[Dict]:
    """Return saved scans ordered from newest to oldest."""
    initialize_database(db_path)
    with closing(_get_connection(db_path)) as conn:
        if limit is not None:
            cursor = conn.execute(
                "SELECT * FROM scans ORDER BY id DESC LIMIT ?",
                (int(limit),),
            )
        else:
            cursor = conn.execute("SELECT * FROM scans ORDER BY id DESC")
        rows = cursor.fetchall()
    return [_row_to_dict(row) for row in rows]


def get_scan_by_id(
    scan_id: int,
    db_path: PathLike = DATABASE_PATH,
) -> Optional[Dict]:
    """Return a single scan record by ID, or None if not found."""
    initialize_database(db_path)
    with closing(_get_connection(db_path)) as conn:
        cursor = conn.execute(
            "SELECT * FROM scans WHERE id = ?",
            (int(scan_id),),
        )
        row = cursor.fetchone()
    return _row_to_dict(row) if row is not None else None


def delete_scan(
    scan_id: int,
    db_path: PathLike = DATABASE_PATH,
) -> bool:
    """Delete a single scan record by ID. Returns True if a row was deleted."""
    initialize_database(db_path)
    with closing(_get_connection(db_path)) as conn:
        with conn:
            cursor = conn.execute(
                "DELETE FROM scans WHERE id = ?",
                (int(scan_id),),
            )
            return cursor.rowcount > 0


def clear_scan_history(db_path: PathLike = DATABASE_PATH) -> int:
    """Delete all scan records and return the number of rows removed."""
    initialize_database(db_path)
    with closing(_get_connection(db_path)) as conn:
        with conn:
            cursor = conn.execute("DELETE FROM scans")
            return int(cursor.rowcount)


def get_scan_statistics(db_path: PathLike = DATABASE_PATH) -> Dict:
    """Compute summary statistics from persisted scan records."""
    initialize_database(db_path)
    with closing(_get_connection(db_path)) as conn:
        summary_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_scans,
                COALESCE(SUM(CASE WHEN healthy = 1 THEN 1 ELSE 0 END), 0) AS healthy_scans,
                COALESCE(SUM(CASE WHEN healthy = 0 THEN 1 ELSE 0 END), 0) AS diseased_scans,
                COALESCE(AVG(confidence), 0.0) AS average_confidence
            FROM scans
            """
        ).fetchone()

        crop_rows = conn.execute(
            """
            SELECT crop_name, COUNT(*) AS count
            FROM scans
            GROUP BY crop_name
            ORDER BY count DESC, crop_name ASC
            """
        ).fetchall()

        disease_rows = conn.execute(
            """
            SELECT class_name, crop_name, disease_name, COUNT(*) AS count
            FROM scans
            GROUP BY class_name, crop_name, disease_name
            ORDER BY count DESC, class_name ASC
            """
        ).fetchall()

    return {
        "total_scans": int(summary_row["total_scans"]),
        "healthy_scans": int(summary_row["healthy_scans"]),
        "diseased_scans": int(summary_row["diseased_scans"]),
        "average_confidence": float(summary_row["average_confidence"]),
        "crop_counts": {row["crop_name"]: int(row["count"]) for row in crop_rows},
        "disease_counts": [
            {
                "class_name": row["class_name"],
                "crop_name": row["crop_name"],
                "disease_name": row["disease_name"],
                "count": int(row["count"]),
            }
            for row in disease_rows
        ],
    }
