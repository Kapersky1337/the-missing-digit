"""Exercise the installed command and its module entry point in a clean directory."""

import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from met_csv_guard import audit


ROOT = Path(__file__).resolve().parents[1]
GOOD = ROOT / "examples/before.csv"
BAD = ROOT / "examples/after.csv"


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.cli = shutil.which("met-csv-guard", path=str(Path(sys.executable).parent))
        self.assertIsNotNone(self.cli, "Install the package in this environment first.")

    def run_cli(self, *args):
        return subprocess.run([self.cli, *args], cwd=self.base, capture_output=True, text=True)

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("0.1.0", result.stdout)

    def test_install_and_reference(self):
        prior = BAD.read_bytes()
        self.assertEqual(self.run_cli(GOOD).returncode, 0)
        result = self.run_cli(BAD, "--reference", GOOD)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report, audit(BAD, GOOD))
        self.assertEqual(report["counts"]["objects_flagged"], 4)
        self.assertEqual(report["counts"]["exact_digit_loss"], 4)
        self.assertEqual(report["examples"]["different_credit_counts"], ["35"])
        self.assertEqual(prior, BAD.read_bytes())

    def test_no_reference(self):
        result = subprocess.run([sys.executable, "-m", "met_csv_guard", BAD],
                                cwd=self.base, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["counts"]["objects_flagged"], 1)

    def test_unusable_input(self):
        for args in [("absent.csv",), (GOOD, "--reference", BAD)]:
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)
            self.assertIn("Audit unavailable", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_legacy_header_quoted_cell_and_bom(self):
        path = self.base / "early.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as out:
            wr = csv.writer(out)
            wr.writerow(["Object ID", "Artist Display Name", "Constiuent ID"])
            wr.writerow(["10", "Bela Lyon Pratt", "108"])
            wr.writerow(["12", "Example, Surname| ", "1200|1201"])
        report = audit(path, GOOD)
        self.assertEqual(report["examples"], {"exact_digit_loss":["10"], "blank_credit":["12"]})

    def test_empty_and_malformed(self):
        path = self.base / "bad.csv"
        for value in [b"", b"Object ID,Artist Display Name,Constituent ID\n1,\xff,103\n",
                      b"Object ID,Artist Display Name,Constituent ID\n1,name\n"]:
            path.write_bytes(value)
            self.assertEqual(self.run_cli(path).returncode, 2)


if __name__ == "__main__":
    unittest.main()
