
import sqlite3
import os
import json
from datetime import datetime


PROJECT_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
DATABASE_PATH = os.path.join(DATA_DIR, "observations.db")


def get_connection():
    """Create a database connection."""

    os.makedirs(DATA_DIR, exist_ok=True)

    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    """Create the observations table if it does not exist."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            image_name TEXT,
            latitude REAL,
            longitude REAL,
            detections TEXT,
            total_objects INTEGER
        )
    """)

    connection.commit()
    connection.close()


def save_observation(image_name, latitude, longitude, detections):
    """Save one image's detection results."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO observations (
            timestamp,
            image_name,
            latitude,
            longitude,
            detections,
            total_objects
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(timespec="seconds"),
        image_name,
        latitude,
        longitude,
        json.dumps(detections),
        len(detections)
    ))

    connection.commit()
    observation_id = cursor.lastrowid
    connection.close()

    return observation_id


def get_all_observations():
    """Retrieve all saved observations."""

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM observations
        ORDER BY timestamp DESC
    """)

    records = [dict(row) for row in cursor.fetchall()]

    connection.close()

    for record in records:
        record["detections"] = json.loads(
            record["detections"] or "[]"
        )

    return records
