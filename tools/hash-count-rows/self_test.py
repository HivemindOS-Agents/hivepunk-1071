import tempfile
import unittest
from pathlib import Path

import hash_count_rows


class HashCountRowsTests(unittest.TestCase):
    def test_counts_per_row(self):
        self.assertEqual(hash_count_rows.count_hashes_in_text("a#b##c"), [3])
        self.assertEqual(hash_count_rows.count_hashes_in_text("# heading\nplain\n## sub"), [1, 0, 2])
        self.assertEqual(hash_count_rows.count_hashes_in_text("no hash\n####"), [0, 4])

    def test_empty_and_blank_rows(self):
        self.assertEqual(hash_count_rows.count_hashes_in_text(""), [])
        self.assertEqual(hash_count_rows.count_hashes_in_text("\n#\n"), [0, 1])

    def test_total_and_format(self):
        counts = hash_count_rows.count_hashes_in_text("##\nx\n#")
        self.assertEqual(hash_count_rows.total_hashes(counts), 3)
        self.assertEqual(hash_count_rows.format_output(counts), "row 1: 2\nrow 2: 0\nrow 3: 1\ntotal: 3")
        self.assertEqual(hash_count_rows.format_output([]), "total: 0")

    def test_lines_and_file(self):
        self.assertEqual(hash_count_rows.count_hashes_in_lines(["a#", "##", ""]), [1, 2, 0])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("# one\ntwo ##\n", encoding="utf-8")
            text = path.read_text(encoding="utf-8")
            self.assertEqual(hash_count_rows.count_hashes_in_text(text), [1, 2])

    def test_main_text_and_file(self):
        self.assertEqual(hash_count_rows.main(["a#b\n##"]), 0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.txt"
            path.write_text("###\nplain", encoding="utf-8")
            self.assertEqual(hash_count_rows.main(["--file", str(path)]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
