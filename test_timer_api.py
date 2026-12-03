import sqlite3
import unittest
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from timer_service.app import create_app


class TimerApiTest(unittest.TestCase):
    def test_post_creates_a_timer_and_returns_its_id(self):
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "timers.sqlite3"
            with TestClient(create_app(db_path)) as client:
                before = datetime.now(UTC)
                response = client.post(
                    "/timers", json={"duration_minutes": 25, "message": "Размяться"}
                )
                after = datetime.now(UTC)

            self.assertEqual(response.status_code, 201)
            timer = response.json()
            due_at = datetime.fromisoformat(timer["due_at"])
            delay = timedelta(minutes=25)
            self.assertLessEqual(before + delay, due_at)
            self.assertLessEqual(due_at, after + delay)

            with closing(sqlite3.connect(db_path)) as connection:
                row = connection.execute(
                    "SELECT due_at, message, shown_at FROM timers WHERE id = ?",
                    (timer["id"],),
                ).fetchone()

            self.assertEqual(row, (due_at.isoformat(), "Размяться", None))

    def test_post_rejects_invalid_timers_without_saving_them(self):
        invalid_requests = (
            {"duration_minutes": 0, "message": "Размяться"},
            {"duration_minutes": 1, "message": "   "},
            {"duration_minutes": 10**12, "message": "Размяться"},
        )
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "timers.sqlite3"
            with TestClient(create_app(db_path)) as client:
                for payload in invalid_requests:
                    with self.subTest(payload=payload):
                        response = client.post("/timers", json=payload)
                        self.assertEqual(response.status_code, 422)

            with closing(sqlite3.connect(db_path)) as connection:
                count = connection.execute("SELECT COUNT(*) FROM timers").fetchone()

            self.assertEqual(count, (0,))
