"""Self-test for pipe_count_rows using inline-string samples only."""

import tempfile
import unittest
from pathlib import Path

from pipe_count_rows import count_pipes, count_pipes_in_file, format_report, main, total_pipes


class PipeCountRowsTest(unittest.TestCase):
    def test_single_row(self):
        self.assertEqual(count_pipes("a|b|c"), [2])

    def test_multiple_rows(self):
        self.assertEqual(count_pipes("a|b\nno pipes\n|||"), [1, 0, 3])

    def test_empty_text_has_no_rows(self):
        self.assertEqual(count_pipes(""), [])

    def test_single_newline_is_one_empty_row(self):
        self.assertEqual(count_pipes("\n"), [0])

    def test_trailing_newline_adds_no_row(self):
        self.assertEqual(count_pipes("|\n||\n"), [1, 2])

    def test_crlf_rows(self):
        self.assertEqual(count_pipes("|\r\n||\r\n"), [1, 2])

    def test_other_characters_ignored(self):
        self.assertEqual(count_pipes("a b\tc:d"), [0])

    def test_total(self):
        self.assertEqual(total_pipes([1, 0, 3]), 4)
        self.assertEqual(total_pipes([]), 0)

    def test_format_report(self):
        self.assertEqual(format_report([1, 0, 3]), "row 1: 1\nrow 2: 0\nrow 3: 3\ntotal: 4\n")
        self.assertEqual(format_report([]), "total: 0\n")

    def test_count_pipes_in_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("a|b\nnone\n|||\n", encoding="utf-8")
            self.assertEqual(count_pipes_in_file(str(path)), [1, 0, 3])

    def test_main_with_literal_text(self):
        self.assertEqual(main(["a|b|c"]), 0)

    def test_main_with_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("|\n", encoding="utf-8")
            self.assertEqual(main(["--file", str(path)]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
