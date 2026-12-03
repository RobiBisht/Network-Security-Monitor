import sqlite3
from pathlib import Path


def get_db(database_path):

    connection = sqlite3.connect(database_path)

    # Return database rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    return connection


def init_db(database_path):

    # Ensure database directory exists
    Path(database_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = get_db(database_path)

    cursor = connection.cursor()

    # Devices table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT NOT NULL UNIQUE,
            mac_address TEXT,
            hostname TEXT,
            status TEXT DEFAULT 'Unknown',
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Security events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT DEFAULT 'Low',
            source_ip TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()
