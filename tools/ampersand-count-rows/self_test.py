import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import ampersand_count_rows


class AmpersandCountRowsTest(unittest.TestCase):
    def test_counts_per_row(self):
        self.assertEqual(ampersand_count_rows.count_ampersands("a&b\n&&\nno\n"), [1, 2, 0])

    def test_empty_and_no_ampersand(self):
        self.assertEqual(ampersand_count_rows.count_ampersands(""), [])
        self.assertEqual(ampersand_count_rows.count_ampersands("plain\nrows"), [0, 0])

    def test_row_and_total(self):
        self.assertEqual(ampersand_count_rows.count_ampersands_in_row("&x&&"), 3)
        self.assertEqual(ampersand_count_rows.total_ampersands([1, 2, 0]), 3)
        self.assertEqual(ampersand_count_rows.total_ampersands([]), 0)

    def test_format_report(self):
        self.assertEqual(ampersand_count_rows.format_report([1, 2, 0]), "row 1: 1\nrow 2: 2\nrow 3: 0\ntotal: 3")
        self.assertEqual(ampersand_count_rows.format_report([]), "total: 0")

    def test_run_cli_literal(self):
        out = StringIO()
        with redirect_stdout(out):
            code = ampersand_count_rows.run_cli(["a&b\n&&"])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "row 1: 1\nrow 2: 2\ntotal: 3\n")

    def test_run_cli_file(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("x&y&z\nnone\n&\n", encoding="utf-8")
            out = StringIO()
            with redirect_stdout(out):
                code = ampersand_count_rows.run_cli(["--file", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), "row 1: 2\nrow 2: 0\nrow 3: 1\ntotal: 3\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
