import tempfile
import unittest
from pathlib import Path

from plus_count_rows import count_plus_per_row, count_text, format_counts, main


class PlusCountRowsTest(unittest.TestCase):
    def test_counts_per_row(self):
        self.assertEqual(count_plus_per_row("a+b++c\nno plus\n+++"), [3, 0, 3])

    def test_empty_text(self):
        self.assertEqual(count_plus_per_row(""), [])
        self.assertEqual(count_text(""), "total: 0\n")

    def test_single_row_no_plus(self):
        self.assertEqual(count_plus_per_row("hello"), [0])

    def test_format_counts(self):
        self.assertEqual(format_counts([1, 2]), "1: 1\n2: 2\ntotal: 3\n")

    def test_count_text(self):
        self.assertEqual(count_text("a+b\n++"), "1: 1\n2: 2\ntotal: 3\n")

    def test_main_with_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("x+y\nz\n++\n", encoding="utf-8")
            self.assertEqual(main(["--file", str(path)]), 0)

    def test_main_with_literal_text(self):
        self.assertEqual(main(["a+b"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
