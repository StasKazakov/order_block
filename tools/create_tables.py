import sqlite3
from core.setings import db_filename

def create_tables():
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()

        # Create table closest_orderblocks
        conn.execute("""
            CREATE TABLE IF NOT EXISTS closest_orderblocks (
                timestamp INTEGER,
                high REAL,
                low REAL,
                type TEXT,
                dataframe TEXT,
                currency TEXT,
                size REAL
            )
        """)

        # Create table orderblocks_all
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orderblocks_all (
                timestamp INTEGER,
                high REAL,
                low REAL,
                type TEXT,
                dataframe TEXT,
                currency TEXT,
                size REAL
            )
        """)

        # Create a table signals if it doesn't exist.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                time_price TEXT,
                dataframe TEXT,
                high REAL,
                low REAL,
                current_price REAL,
                signals INTEGER
            );
        """)