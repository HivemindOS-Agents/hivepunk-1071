"""Self-test for semicolon_count_rows using inline samples and a temp file."""

import tempfile
import unittest
from pathlib import Path

import semicolon_count_rows


class CountTests(unittest.TestCase):
    def test_inline_samples(self):
        self.assertEqual(semicolon_count_rows.count_semicolons_per_row("a;b;c"), [2])
        self.assertEqual(semicolon_count_rows.count_semicolons_per_row("a;b\nnone\n;;"), [1, 0, 2])
        self.assertEqual(semicolon_count_rows.count_semicolons_per_row(""), [])
        self.assertEqual(semicolon_count_rows.count_semicolons_per_row("no marks"), [0])

    def test_total_and_report(self):
        counts, total = semicolon_count_rows.summarise("a;b\nnone\n;;")
        self.assertEqual(counts, [1, 0, 2])
        self.assertEqual(total, 3)
        self.assertEqual(
            semicolon_count_rows.format_report("a;b\nnone\n;;"),
            "row 1: 1\nrow 2: 0\nrow 3: 2\ntotal: 3\n",
        )

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("x;y;z\nplain\n;", encoding="utf-8")
            text = semicolon_count_rows.read_input("ignored", str(path))
            self.assertEqual(semicolon_count_rows.count_semicolons_per_row(text), [2, 0, 1])
            self.assertEqual(semicolon_count_rows.summarise(text), ([2, 0, 1], 3))

    def test_literal_passthrough(self):
        self.assertEqual(semicolon_count_rows.read_input("a;b", None), "a;b")


if __name__ == "__main__":
    unittest.main(verbosity=2)
