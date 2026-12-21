"""Small fixtures for export checks."""

import csv
from pathlib import Path
import tempfile
import unittest
from guard import audit


class Audit(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = Path(d.name)
        self.rows = [
            ["35", "Paulding Farnham|Tiffany & Co.", "1083|162539"],
            ["10", "Bela Lyon Pratt", "1080"],
        ]
        self.good = self.export(self.rows, name="reference")

    def export(self, rows, name="candidate"):
        p = self.base / name
        with p.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Object ID", "Artist Display Name", "Constituent ID"])
            w.writerows(rows)
        return p

    def test_intact(self):
        self.assertTrue(audit(self.good)["passed"])

    def test_shortened(self):
        for row in self.rows:
            row[2] = row[2].replace("|", "")[:-1]
        r = audit(self.export(self.rows), self.good)
        self.assertFalse(r["passed"])
        self.assertEqual(r["counts"]["exact_digit_loss"], 2)
        self.assertEqual(r["counts"]["different_credit_counts"], 1)

    def test_reassignment(self):
        self.rows[1][2] = "234510"
        r = audit(self.export(self.rows), self.good)
        self.assertTrue(r["passed"])
        self.assertEqual(r["counts"]["other_changes_for_review"], 1)

    def test_double(self):
        with self.assertRaises(ValueError):
            audit(self.export(self.rows * 2))

    def test_malformed(self):
        for tok in ["", "1083|", "1083|1.63E+02"]:
            self.rows[0][2] = tok
            self.assertFalse(audit(self.export(self.rows))["passed"])

    def test_empty(self):
        with self.assertRaises(ValueError):
            audit(self.export([]))


if __name__ == "__main__":
    unittest.main()
