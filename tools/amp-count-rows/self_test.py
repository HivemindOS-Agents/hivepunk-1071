"""Self-test for amp_count_rows using inline samples and a temp file."""

import tempfile
import unittest
from pathlib import Path

import amp_count_rows


class TestAmpCountRows(unittest.TestCase):
    def test_count_amp_inline(self):
        self.assertEqual(amp_count_rows.count_amp("a & b"), 1)
        self.assertEqual(amp_count_rows.count_amp("x&&y"), 2)
        self.assertEqual(amp_count_rows.count_amp("no ampersand"), 0)
        self.assertEqual(amp_count_rows.count_amp(""), 0)
        self.assertEqual(amp_count_rows.count_amp("&"), 1)
        self.assertEqual(amp_count_rows.count_amp("a?b!c/d"), 0)

    def test_count_rows_and_total(self):
        rows = ["a & b", "no ampersand", "x&&y", ""]
        self.assertEqual(amp_count_rows.count_rows(rows), [1, 0, 2, 0])
        self.assertEqual(amp_count_rows.total_count(rows), 3)
        self.assertEqual(amp_count_rows.count_rows([]), [])
        self.assertEqual(amp_count_rows.total_count([]), 0)

    def test_format_output(self):
        rows = ["a & b", "no ampersand", "x&&y"]
        self.assertEqual(
            amp_count_rows.format_output(rows),
            "Row 1: 1\nRow 2: 0\nRow 3: 2\nTotal: 3\n",
        )
        self.assertEqual(amp_count_rows.format_output([]), "Total: 0\n")

    def test_run_literal_rows(self):
        self.assertEqual(
            amp_count_rows.run(["a & b", "x&&y"]),
            "Row 1: 1\nRow 2: 2\nTotal: 3\n",
        )
        self.assertEqual(amp_count_rows.run([]), "Total: 0\n")

    def test_run_with_temp_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.txt"
            path.write_text("a & b\nplain\nx&&y\n", encoding="utf-8")
            self.assertEqual(
                amp_count_rows.rows_from_file(str(path)),
                ["a & b", "plain", "x&&y"],
            )
            self.assertEqual(
                amp_count_rows.run(["--file", str(path)]),
                "Row 1: 1\nRow 2: 0\nRow 3: 2\nTotal: 3\n",
            )

    def test_file_overrides_literal_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.txt"
            path.write_text("&\n", encoding="utf-8")
            self.assertEqual(
                amp_count_rows.run(["--file", str(path), "ignored&&&"]),
                "Row 1: 1\nTotal: 1\n",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
