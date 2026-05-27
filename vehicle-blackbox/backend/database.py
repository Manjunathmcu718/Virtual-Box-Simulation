# database.py - SQLite setup and helper functions
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'blackbox.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS vehicle_data (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp    TEXT NOT NULL,
            speed        REAL NOT NULL,
            temperature  REAL NOT NULL,
            acceleration REAL NOT NULL,
            is_anomaly   INTEGER DEFAULT 0,
            anomaly_type TEXT DEFAULT 'none',
            anomaly_msg  TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()
