"""Boundary tests for exact filtering, collisions and the control experiment."""
import unittest

from check import CID, OID, check_key, exact_rows, experiments, index, read


class FieldTests(unittest.TestCase):
    def test_exact_field(self):
        dec = read("dec14.csv")
        extra = read("search.csv")
        variants = [{OID: "1", CID: v} for v in ("162290", "016229", "16229 ", "16229|1", "16229.0", "")]
        self.assertEqual(exact_rows(dec + extra + variants), dec)
        self.assertEqual(exact_rows(extra), [])

    def test_duplicate_object(self):
        row = read("dec14.csv")[0]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            index([row, row])

    def test_label_tripwire(self):
        first, *others = read("dec14.csv")
        check_key([first, *others[:2]])
        with self.assertRaisesRegex(ValueError, "sort labels"):
            check_key([first, *others])
        with self.assertRaisesRegex(ValueError, "Multiple credits"):
            check_key([dict(first, **{"Artist Role": "Artist|Publisher"})])
        with self.assertRaisesRegex(ValueError, "Missing"):
            check_key([dict(first, **{CID: ""})])

    def test_only_field_changed(self):
        cases = experiments()
        for early, late, fixed in zip(cases["early"], cases["late"], cases["control"], strict=True):
            self.assertEqual(fixed[CID], early[CID])
            self.assertEqual({k for k in late if late[k] != fixed[k]}, {CID})


if __name__ == "__main__":
    unittest.main()
