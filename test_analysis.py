import sqlite3
import tempfile
import unittest
from pathlib import Path

from analysis import DATA, QUERIES, SCHEMA, load_claims, write_report


class ClaimsTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.executescript(SCHEMA)
        self.addCleanup(self.conn.close)

    def test_all_sample_records_import(self):
        load_claims(self.conn, DATA)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 60)

    def test_overview_reconciles(self):
        load_claims(self.conn, DATA)
        total, claimed, paid, paid_count, rejected, pending = self.conn.execute(QUERIES["Overview"]).fetchone()
        self.assertEqual(total, paid_count + rejected + pending)
        self.assertLessEqual(paid, claimed)
        self.assertGreater(paid, 0)

    def test_monthly_totals_reconcile(self):
        load_claims(self.conn, DATA)
        monthly = self.conn.execute(QUERIES["Monthly trend"]).fetchall()
        self.assertEqual(sum(row[1] for row in monthly), 60)
        self.assertEqual(sum(row[2] for row in monthly),
                         self.conn.execute("SELECT SUM(claimed_rand) FROM claims").fetchone()[0])

    def test_pending_excluded_from_approval_rate(self):
        self.conn.executemany("INSERT INTO claims VALUES (?, '2026-01-01', 'Gauteng', 'Motor', ?, 1000)",
                              [("C1", "Paid"), ("C2", "Rejected"), ("C3", "Pending")])
        self.assertEqual(self.conn.execute(QUERIES["Approval rate (decided claims only)"]).fetchone(),
                         ("Motor", 2, 50.0))

    def test_all_pending_approval_rate_undefined(self):
        self.conn.execute("INSERT INTO claims VALUES ('C1', '2026-01-01', 'Gauteng', 'Motor', 'Pending', 1000)")
        self.assertEqual(self.conn.execute(QUERIES["Approval rate (decided claims only)"]).fetchone(),
                         ("Motor", 0, None))

    def test_invalid_amount_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.csv"
            path.write_text("claim_id,claim_date,province,category,status,claimed_rand\n"
                            "C1,2026-01-01,Gauteng,Motor,Paid,-1000\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_claims(self.conn, path)

    def test_duplicate_ids_rollback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicate.csv"
            header = "claim_id,claim_date,province,category,status,claimed_rand\n"
            row = "C1,2026-01-01,Gauteng,Motor,Paid,1000\n"
            path.write_text(header + row + row, encoding="utf-8")
            with self.assertRaises(sqlite3.IntegrityError):
                load_claims(self.conn, path)
            self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 0)

    def test_report_created(self):
        load_claims(self.conn, DATA)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "summary.md"
            write_report(self.conn, path)
            self.assertIn("Monthly trend", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
