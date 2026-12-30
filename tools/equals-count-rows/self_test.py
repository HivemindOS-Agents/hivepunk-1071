"""Self-test for equals_count_rows using inline samples and a temporary file."""
import tempfile
import unittest
from pathlib import Path

import equals_count_rows


class EqualsCountRowsTest(unittest.TestCase):
    def test_counts_per_row(self):
        self.assertEqual(equals_count_rows.count_equals_per_row("a=b==c\nno equals\n==\n"), [3, 0, 2])

    def test_empty_text(self):
        self.assertEqual(equals_count_rows.count_equals_per_row(""), [])
        self.assertEqual(equals_count_rows.format_report(""), "total: 0\n")

    def test_total(self):
        self.assertEqual(equals_count_rows.total_equals([3, 0, 2]), 5)
        self.assertEqual(equals_count_rows.format_report("x=1\ny\nz==3\n"), "row 1: 1\nrow 2: 0\nrow 3: 2\ntotal: 3\n")

    def test_read_input_from_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("a=b\nc\nd==e\n", encoding="utf-8")
            text = equals_count_rows.read_input(None, str(path))
            self.assertEqual(equals_count_rows.count_equals_per_row(text), [1, 0, 2])
            self.assertEqual(equals_count_rows.read_input("literal=", None), "literal=")

    def test_main_with_literal_text(self):
        self.assertEqual(equals_count_rows.main(["a=b==c"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
