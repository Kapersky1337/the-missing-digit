"""Offline regression tests. Run with python3 -B -m unittest."""
import csv
import json
import unittest

import audit as a


def load(number):
    return json.loads((a.DATA / f"{number}.json").read_text())


def replay():
    with (a.DATA / "groups.csv").open() as source:
        rows = list(csv.DictReader(source))
    auth = json.loads((a.DATA / "authorities.json").read_text())
    return a.audit(rows, auth, load)


class TestAudit(unittest.TestCase):
    def test_counts(self):
        result, cases = replay()
        self.assertEqual([f["affected"] for f in result["families"]], [3, 9, 23])
        self.assertEqual(sum(e["both_present"] for e in cases), 7)
        self.assertEqual(sum(e["artist_mirror"] for e in cases), 3)
        self.assertEqual(len({e["object"] for e in cases}), 35)

    def test_patch_scope_and_reapplication(self):
        for entry in replay()[1]:
            obj = entry["object"]
            raw = load(obj)
            patched = a.proposed_copy(raw, entry)
            self.assertEqual(raw, load(obj))
            for idx, person in enumerate(raw["constituents"]):
                changed = patched["constituents"][idx]
                fields = {k for k in person if person[k] != changed[k]}
                allowed = {"constituentWikidata_URL", "constituentULAN_URL"}
                self.assertEqual(fields, allowed if idx == entry["api_slot"] else set())
            with self.assertRaises(ValueError):
                a.proposed_copy(patched, entry)
            stale = load(obj)
            stale["constituents"][entry["api_slot"]]["constituentID"] = 0
            with self.assertRaises(ValueError):
                a.proposed_copy(stale, entry)

    def test_wrong_relationship(self):
        auth = json.loads((a.DATA / "authorities.json").read_text())
        auth["Q6688118"]["gettySiblings"] = []
        with self.assertRaises(ValueError):
            a.verify_pair(auth, "Q770625", "Q6688118")


if __name__ == "__main__":
    unittest.main()
