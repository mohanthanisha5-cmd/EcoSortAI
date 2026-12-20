
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "ecosort_history.db"


def get_reward_connection():
    return sqlite3.connect(DB_PATH)


def initialize_rewards():

    with get_reward_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS rewards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                points INTEGER NOT NULL,
                reason TEXT NOT NULL,
                reward_date TEXT NOT NULL
            )
        """)


def award_points(points=10, reason="Waste image scan"):

    reward_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_reward_connection() as conn:

        conn.execute("""
            INSERT INTO rewards
            (points, reason, reward_date)
            VALUES (?, ?, ?)
        """, (points, reason, reward_date))


def get_total_points():

    with get_reward_connection() as conn:

        cursor = conn.execute(
            "SELECT COALESCE(SUM(points), 0) FROM rewards"
        )

        return cursor.fetchone()[0]


def get_reward_history():

    with get_reward_connection() as conn:

        cursor = conn.execute("""
            SELECT points, reason, reward_date
            FROM rewards
            ORDER BY id DESC
        """)

        return cursor.fetchall()


initialize_rewards()
