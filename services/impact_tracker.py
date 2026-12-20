import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "ecosort_history.db"

# EPA mixed-recyclables reference estimate:
# 2.83 metric tonnes CO2e per US short ton.
CO2_FACTOR_KG_PER_KG = (2.83 * 1000) / 907.18474

RECYCLABLE_CATEGORIES = [
    "Cardboard",
    "Glass",
    "Metal",
    "Paper",
    "Plastic"
]

ALL_CATEGORIES = RECYCLABLE_CATEGORIES + ["Trash"]


def get_impact_connection():
    return sqlite3.connect(DB_PATH)


def initialize_impact_database():
    with get_impact_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS impact_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                weight_kg REAL NOT NULL,
                recorded_date TEXT NOT NULL
            )
        """)


def save_impact_entry(category, weight_kg):
    if category not in ALL_CATEGORIES:
        raise ValueError("Invalid waste category.")

    if float(weight_kg) <= 0:
        raise ValueError("Weight must be greater than zero.")

    recorded_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_impact_connection() as conn:
        conn.execute("""
            INSERT INTO impact_entries
            (category, weight_kg, recorded_date)
            VALUES (?, ?, ?)
        """, (category, float(weight_kg), recorded_date))


def get_impact_entries():
    with get_impact_connection() as conn:
        cursor = conn.execute("""
            SELECT id, category, weight_kg, recorded_date
            FROM impact_entries
            ORDER BY id DESC
        """)
        return cursor.fetchall()


def get_impact_summary():
    with get_impact_connection() as conn:
        cursor = conn.execute("""
            SELECT category, SUM(weight_kg)
            FROM impact_entries
            GROUP BY category
        """)
        return {
            category: float(weight)
            for category, weight in cursor.fetchall()
        }


def delete_impact_entry(entry_id):
    with get_impact_connection() as conn:
        conn.execute(
            "DELETE FROM impact_entries WHERE id = ?",
            (entry_id,)
        )


def clear_impact_entries():
    with get_impact_connection() as conn:
        conn.execute("DELETE FROM impact_entries")


initialize_impact_database()