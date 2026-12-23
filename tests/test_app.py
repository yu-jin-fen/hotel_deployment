import os
import unittest
from datetime import date
from unittest.mock import MagicMock, patch

# Dummy configuration used only for mocked unit tests; no actual connections.
os.environ.setdefault("DATABASE_URL", "postgresql://localhost/hotel")
os.environ.setdefault("SECRET_KEY", "unit-test-only")
from app import app


class BookingTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()
        self.conn = MagicMock()
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.cursor.fetchall.return_value = [
            (date(2027, 1, 1), date(2027, 1, 2), "Demo Guest A", ["101"])
        ]
        self.connect = patch("app.psycopg2.connect", return_value=self.conn)
        self.mock_connect = self.connect.start()
        self.addCleanup(self.connect.stop)

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Demo Guest A", response.data)
        self.assertIn(b'name="check_in"', response.data)
        self.assertIn(b'name="room"', response.data)
        self.assertIn('FROM "BookOrder"', self.cursor.execute.call_args.args[0])
        self.conn.close.assert_called_once()

    def test_valid_booking(self):
        response = self.client.post("/book", data={
            "check_in": "2027-01-01", "check_out": "2027-01-02",
            "name": "New Guest", "phone": "000-000-0000", "room": "101"
        })
        self.assertEqual(response.status_code, 302)
        sql, values = self.cursor.execute.call_args.args
        self.assertIn('INSERT INTO "BookOrder"', sql)
        self.assertEqual(values, (date(2027, 1, 1), date(2027, 1, 2),
                                  "New Guest", "000-000-0000", ["101"]))
        self.conn.close.assert_called_once()

    def test_invalid_dates(self):
        response = self.client.post("/book", data={
            "check_in": "2027-01-02", "check_out": "2027-01-01",
            "name": "New Guest", "phone": "000-000-0000", "room": "101"
        })
        self.assertEqual(response.status_code, 302)
        self.mock_connect.assert_not_called()

    def test_missing_fields(self):
        response = self.client.post("/book", data={
            "check_in": "2027-01-01", "check_out": "2027-01-02"
        })
        self.assertEqual(response.status_code, 302)
        self.mock_connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
