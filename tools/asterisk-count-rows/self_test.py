"""Self-test for asterisk_count_rows using inline-string samples."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import asterisk_count_rows


class TestAsteriskCountRows(unittest.TestCase):
    def test_count_asterisks(self):
        self.assertEqual(asterisk_count_rows.count_asterisks("a*b**c"), 3)
        self.assertEqual(asterisk_count_rows.count_asterisks("no stars"), 0)
        self.assertEqual(asterisk_count_rows.count_asterisks("***"), 3)
        self.assertEqual(asterisk_count_rows.count_asterisks(""), 0)
        self.assertEqual(asterisk_count_rows.count_asterisks("*a*b*"), 3)

    def test_count_rows(self):
        rows = ["a*b**c", "no stars", "***", ""]
        self.assertEqual(asterisk_count_rows.count_rows(rows), [3, 0, 3, 0])
        self.assertEqual(asterisk_count_rows.count_rows([]), [])

    def test_split_rows(self):
        self.assertEqual(asterisk_count_rows.split_rows(""), [])
        self.assertEqual(asterisk_count_rows.split_rows("a*b\n***"), ["a*b", "***"])
        self.assertEqual(asterisk_count_rows.split_rows("single*"), ["single*"])

    def test_format_output(self):
        self.assertEqual(
            asterisk_count_rows.format_output([3, 0, 3]),
            "row 1: 3\nrow 2: 0\nrow 3: 3\ntotal: 6",
        )
        self.assertEqual(asterisk_count_rows.format_output([]), "total: 0")
        self.assertEqual(asterisk_count_rows.format_output([0]), "row 1: 0\ntotal: 0")

    def test_main_text(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = asterisk_count_rows.main(["a*b\n***"])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "row 1: 1\nrow 2: 3\ntotal: 4\n")

    def test_main_empty_text(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = asterisk_count_rows.main([""])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "total: 0\n")

    def test_main_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("a*b**c\nno stars\n***\n", encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = asterisk_count_rows.main(["--file", str(path)])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "row 1: 3\nrow 2: 0\nrow 3: 3\ntotal: 6\n")

    def test_main_missing_file(self):
        with TemporaryDirectory() as tmp:
            missing = str(Path(tmp) / "missing.txt")
            err = io.StringIO()
            with redirect_stderr(err):
                code = asterisk_count_rows.main(["--file", missing])
        self.assertEqual(code, 1)
        self.assertTrue(err.getvalue().startswith("error: "))

    def test_main_both_text_and_file_errors(self):
        err = io.StringIO()
        with redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                asterisk_count_rows.main(["text", "--file", "x.txt"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
