"""Self-test for exclamation_count_rows."""
import tempfile
import unittest
from pathlib import Path

import exclamation_count_rows as tool


class TestExclamationCountRows(unittest.TestCase):
    def test_inline_string_samples(self):
        rows = ["Hello!", "Wow!!", "plain", "", "a!b!c!", "!!!"]
        self.assertEqual(tool.count_exclamation_per_row(rows), [1, 2, 0, 0, 3, 3])
        self.assertEqual(tool.total_exclamation(rows), 9)
        self.assertEqual(tool.count_exclamation("no marks"), 0)
        self.assertEqual(tool.count_exclamation("!"), 1)

    def test_format_report(self):
        self.assertEqual(tool.format_report(["Hi!", "there"]), "row 1: 1\nrow 2: 0\ntotal: 1")
        self.assertEqual(tool.format_report([]), "total: 0")

    def test_temporary_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.txt"
            path.write_text("One!\nTwo!!\nThree\n", encoding="utf-8")
            rows = tool.read_rows_file(str(path))
            self.assertEqual(rows, ["One!", "Two!!", "Three"])
            self.assertEqual(tool.count_exclamation_per_row(rows), [1, 2, 0])
            self.assertEqual(tool.total_exclamation(rows), 3)

    def test_main_literal_rows(self):
        self.assertEqual(tool.main(["Hey!", "plain"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
