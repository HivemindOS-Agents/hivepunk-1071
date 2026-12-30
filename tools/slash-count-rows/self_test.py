"""Self-test for slash_count_rows."""
import tempfile
import unittest
from pathlib import Path

import slash_count_rows


class SlashCountRowsTest(unittest.TestCase):
    def test_inline_string_samples(self):
        self.assertEqual(slash_count_rows.count_slash_in_row("a/b"), 1)
        self.assertEqual(slash_count_rows.count_slash_in_row("no slash"), 0)
        self.assertEqual(slash_count_rows.count_slash_in_row("a/b/c"), 2)
        self.assertEqual(slash_count_rows.count_slash_in_row("/lead/trail/"), 3)
        self.assertEqual(slash_count_rows.count_slash_in_row("//"), 2)
        self.assertEqual(slash_count_rows.count_slash_in_row(""), 0)
        rows = ["a/b", "no slash", "a/b/c"]
        self.assertEqual(slash_count_rows.count_slash_per_row(rows), [1, 0, 2])
        self.assertEqual(slash_count_rows.total_slashes(rows), 3)
        self.assertEqual(slash_count_rows.count_slash_per_row([]), [])
        self.assertEqual(slash_count_rows.total_slashes([]), 0)

    def test_format_output(self):
        self.assertEqual(slash_count_rows.format_output(["a/b", "x"]), "1: 1\n2: 0\ntotal: 1\n")
        self.assertEqual(slash_count_rows.format_output([]), "total: 0\n")

    def test_parse_args(self):
        args = slash_count_rows.parse_args(["a/b", "c"])
        self.assertEqual(list(args.rows), ["a/b", "c"])
        self.assertEqual(args.file, None)
        args2 = slash_count_rows.parse_args(["--file", "input.txt"])
        self.assertEqual(args2.file, "input.txt")

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.txt"
            path.write_text("a/b\nno slash\n/b/\n", encoding="utf-8")
            rows = slash_count_rows.read_rows_from_file(str(path))
            self.assertEqual(rows, ["a/b", "no slash", "/b/"])
            self.assertEqual(slash_count_rows.count_slash_per_row(rows), [1, 0, 2])
            self.assertEqual(slash_count_rows.total_slashes(rows), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
