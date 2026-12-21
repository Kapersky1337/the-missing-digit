"""Boundary conditions for order matching and token segmentation."""

import unittest
from recover import aligned, forced


class Recovery(unittest.TestCase):
    def test_dual(self):
        self.assertEqual(forced([1, 2], "33524361", {}, {1: {"335"}}), [(1, "3352")])

    def test_no_invented_last_digit(self):
        self.assertEqual(forced([1], "16229", {}, {}), [])

    def test_ambiguous_partition(self):
        self.assertEqual(forced([1, 2], "12345678", {}, {}), [])

    def test_invalid_prefix(self):
        self.assertEqual(forced([1, 2], "33524361", {}, {1: {"123"}}), [])

    def test_qualified_name_and_order(self):
        names = [("Giorgio di Sant'Angelo",), ("Example",)]
        api = [(42123, "By Example"), (50246, "After Giorgio di Sant&#39;Angelo")]
        self.assertEqual(aligned([0, 1], "502464212", api, names), ("50246", "42123"))
        self.assertIsNone(aligned([0, 1], "502464210", api, names))

    def test_identical_labels(self):
        self.assertIsNone(
            aligned([0, 0], "11111111", [(11111, "X"), (1111, "X")], [("X",)])
        )


if __name__ == "__main__":
    unittest.main()
