import tempfile
import unittest
from pathlib import Path

from at_count_rows import count_at_in_text, count_at_per_row, format_counts, rows_from_file


class AtCountRowsTest(unittest.TestCase):
    def test_inline_samples(self):
        self.assertEqual(count_at_per_row(["a@b", "no sign", "@@", ""]), [1, 0, 2, 0])
        self.assertEqual(count_at_in_text("x@y\nplain\n@@@"), [1, 0, 3])
        self.assertEqual(count_at_in_text(""), [])

    def test_format_counts(self):
        self.assertEqual(format_counts(["@", "a@b@"]), "1: 1\n2: 2\ntotal: 3\n")
        self.assertEqual(format_counts([]), "total: 0\n")

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.txt"
            path.write_text("one@\nnope\n@@\n", encoding="utf-8")
            rows = rows_from_file(path)
            self.assertEqual(rows, ["one@", "nope", "@@"])
            self.assertEqual(count_at_per_row(rows), [1, 0, 2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
