
import sqlite3
from pathlib import Path
from datetime import datetime

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "ecosort_history.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                confidence REAL NOT NULL,
                prediction_date TEXT NOT NULL
            )
        """)


def save_prediction(category, confidence):
    prediction_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO predictions
            (category, confidence, prediction_date)
            VALUES (?, ?, ?)
        """, (category, float(confidence), prediction_date))


def get_predictions():
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT id, category, confidence, prediction_date
            FROM predictions
            ORDER BY id DESC
        """)

        return cursor.fetchall()


def get_prediction_count():
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM predictions"
        )
        return cursor.fetchone()[0]


def delete_prediction(prediction_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM predictions WHERE id = ?",
            (prediction_id,)
        )


def clear_history():
    with get_connection() as conn:
        conn.execute("DELETE FROM predictions")


# Create database and table automatically
initialize_database()
