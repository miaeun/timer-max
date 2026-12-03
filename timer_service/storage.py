import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "data" / "timers.sqlite3"


def initialize_database(db_path: Path = DATABASE_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS timers (
                id INTEGER PRIMARY KEY,
                due_at TEXT NOT NULL,
                message TEXT NOT NULL,
                shown_at TEXT
            )
            """
        )


def save_timer(due_at: datetime, message: str, *, db_path: Path = DATABASE_PATH) -> int:
    if due_at.utcoffset() is None:
        raise ValueError("The timer's due time must include a time zone.")

    due_at_utc = due_at.astimezone(UTC).isoformat()
    with closing(sqlite3.connect(db_path)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO timers (due_at, message) VALUES (?, ?)",
            (due_at_utc, message),
        )
        timer_id = cursor.lastrowid
        assert timer_id is not None

    return timer_id
