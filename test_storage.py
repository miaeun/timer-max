import sqlite3
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from timer_service import storage


class TimerStorageTest(unittest.TestCase):
    def test_timer_is_committed_to_sqlite(self):
        with TemporaryDirectory() as temporary_directory:
            db_path = Path(temporary_directory) / "data" / "timers.sqlite3"
            storage.initialize_database(db_path)

            moscow = timezone(timedelta(hours=3))
            timer_id = storage.save_timer(
                datetime(2026, 12, 3, 14, 25, tzinfo=moscow),
                "Размяться",
                db_path=db_path,
            )

            storage.initialize_database(db_path)

            with closing(sqlite3.connect(db_path)) as connection:
                row = connection.execute(
                    "SELECT due_at, message, shown_at FROM timers WHERE id = ?",
                    (timer_id,),
                ).fetchone()

            self.assertEqual(row, ("2026-12-03T11:25:00+00:00", "Размяться", None))

    def test_timer_requires_a_time_zone(self):
        with TemporaryDirectory() as temporary_directory:
            db_path = Path(temporary_directory) / "timers.sqlite3"
            with self.assertRaises(ValueError):
                storage.save_timer(
                    datetime(2026, 12, 3, 14, 25), "Размяться", db_path=db_path
                )
