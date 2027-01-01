"""Self-test for underscore_count_rows using inline samples and a temp file."""

import tempfile
import unittest
from pathlib import Path

import underscore_count_rows


class CountUnderscoresTests(unittest.TestCase):
    def test_inline_samples(self):
        self.assertEqual(underscore_count_rows.count_underscores("a_b"), 1)
        self.assertEqual(underscore_count_rows.count_underscores("c__d"), 2)
        self.assertEqual(underscore_count_rows.count_underscores("plain"), 0)
        self.assertEqual(underscore_count_rows.count_underscores(""), 0)
        self.assertEqual(underscore_count_rows.count_underscores("___"), 3)
        self.assertEqual(underscore_count_rows.count_underscores("_a_b_c_"), 4)

    def test_count_rows_and_total(self):
        rows = ["a_b", "c__d", "plain", ""]
        counts = underscore_count_rows.count_rows(rows)
        self.assertEqual(counts, [1, 2, 0, 0])
        self.assertEqual(underscore_count_rows.total_count(counts), 3)
        self.assertEqual(underscore_count_rows.count_rows([]), [])
        self.assertEqual(underscore_count_rows.total_count([]), 0)

    def test_format_report(self):
        rows = ["a_b", "plain"]
        counts = underscore_count_rows.count_rows(rows)
        self.assertEqual(
            underscore_count_rows.format_report(rows, counts),
            "1: 1\n2: 0\ntotal: 1\n",
        )
        self.assertEqual(
            underscore_count_rows.format_report([], []),
            "total: 0\n",
        )

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.txt"
            path.write_text("a_b\nc__d\nplain\n___\n", encoding="utf-8")
            rows = underscore_count_rows.read_rows_from_file(path)
            self.assertEqual(rows, ["a_b", "c__d", "plain", "___"])
            counts = underscore_count_rows.count_rows(rows)
            self.assertEqual(counts, [1, 2, 0, 3])
            self.assertEqual(underscore_count_rows.total_count(counts), 6)

    def test_parse_args(self):
        args = underscore_count_rows.parse_args(["a_b", "c__d"])
        self.assertEqual(args.rows, ["a_b", "c__d"])
        self.assertIsNone(args.file)
        args = underscore_count_rows.parse_args(["--file", "rows.txt"])
        self.assertEqual(args.file, "rows.txt")
        self.assertEqual(args.rows, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
