import runpy
import sqlite3
import unittest
from pathlib import Path


class DatabaseSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model_path = Path(__file__).resolve().parents[1] / "database" / "models.py"
        cls.schema = runpy.run_path(str(model_path))["SCHEMA"]

    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.executescript(self.schema)

    def tearDown(self):
        self.connection.close()

    def test_all_expected_tables_exist(self):
        expected = {
            "schema_version", "counters", "config", "members", "applications",
            "promo_codes", "tasks", "issued_tasks", "reports", "warnings",
            "promotions", "salary_requests", "help_requests", "blacklist", "audit",
            "content_stats", "regulations", "outbox",
        }
        actual = {row[0] for row in self.connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue(expected.issubset(actual), expected - actual)

    def test_channel_config_upsert(self):
        sql = "INSERT INTO config(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value"
        self.connection.execute(sql, ("channel_information", "123456789012345678"))
        self.connection.execute(sql, ("channel_information", "223456789012345678"))
        value = self.connection.execute("SELECT value FROM config WHERE key=?", ("channel_information",)).fetchone()[0]
        self.assertEqual(value, "223456789012345678")

    def test_unique_weekly_report_constraint(self):
        self.connection.execute(
            "INSERT INTO reports(user_id,week_key,game_nick,payload,created_at) VALUES(?,?,?,?,?)",
            ("1", "2026-W51", "Test", "{}", "2026-12-19T00:00:00+00:00"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO reports(user_id,week_key,game_nick,payload,created_at) VALUES(?,?,?,?,?)",
                ("1", "2026-W51", "Test", "{}", "2026-12-19T00:00:00+00:00"),
            )


if __name__ == "__main__":
    unittest.main()
