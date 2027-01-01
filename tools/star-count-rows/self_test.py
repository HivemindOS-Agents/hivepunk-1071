"""Self-test for star_count_rows using inline samples and a temporary file."""
import tempfile
import unittest
from pathlib import Path

import star_count_rows


class StarCountRowsTests(unittest.TestCase):
    def test_counts_per_row_inline(self):
        self.assertEqual(star_count_rows.count_per_row("a*b\n**c\nplain"), [1, 2, 0])

    def test_counts_empty_and_no_stars(self):
        self.assertEqual(star_count_rows.count_per_row(""), [])
        self.assertEqual(star_count_rows.count_per_row("abc"), [0])

    def test_total_and_format(self):
        counts = star_count_rows.count_per_row("*\n***\n*")
        self.assertEqual(star_count_rows.count_total(counts), 5)
        self.assertEqual(star_count_rows.format_output(counts), "row 1: 1\nrow 2: 3\nrow 3: 1\ntotal: 5")

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("a**b\nno stars\n*", encoding="utf-8")
            text = path.read_text(encoding="utf-8")
        self.assertEqual(star_count_rows.count_per_row(text), [2, 0, 1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
