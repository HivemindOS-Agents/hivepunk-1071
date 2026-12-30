"""Self-test for percent_count_rows using inline samples and a temp file."""

import tempfile
import unittest
from pathlib import Path

import percent_count_rows


class PercentCountRowsTest(unittest.TestCase):
    def test_inline_string_samples(self):
        self.assertEqual(percent_count_rows.count_percent_per_row(""), [])
        self.assertEqual(percent_count_rows.count_percent_per_row("no percent"), [0])
        self.assertEqual(percent_count_rows.count_percent_per_row("50% off"), [1])
        self.assertEqual(percent_count_rows.count_percent_per_row("100%% sure"), [2])
        self.assertEqual(
            percent_count_rows.count_percent_per_row("50% off\n100%% sure\nno percent\n"),
            [1, 2, 0],
        )
        self.assertEqual(percent_count_rows.count_percent_per_row("a%b%c\n%d"), [2, 0])

    def test_format_output(self):
        self.assertEqual(
            percent_count_rows.format_output([1, 2, 0]),
            "Row 1: 1\nRow 2: 2\nRow 3: 0\nTotal: 3\n",
        )
        self.assertEqual(percent_count_rows.format_output([]), "Total: 0\n")

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("50% off\n100%% sure\nplain\n", encoding="utf-8")
            self.assertEqual(percent_count_rows.count_percent_in_file(str(path)), [1, 2, 0])
            self.assertEqual(percent_count_rows.main(["--file", str(path)]), 0)

    def test_main_literal_rows(self):
        self.assertEqual(percent_count_rows.main(["50% off", "100%% sure", "plain"]), 0)
        self.assertEqual(percent_count_rows.main(["%"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
