import tempfile
import unittest
from pathlib import Path

import comma_count_rows


class CommaCountRowsTests(unittest.TestCase):
    def test_count_commas_inline(self):
        self.assertEqual(comma_count_rows.count_commas("a,b,c"), [2])
        self.assertEqual(comma_count_rows.count_commas("a,b\nnone\n,,"), [1, 0, 2])
        self.assertEqual(comma_count_rows.count_commas(",,,"), [3])
        self.assertEqual(comma_count_rows.count_commas(""), [])

    def test_format_output_inline(self):
        self.assertEqual(
            comma_count_rows.format_output("a,b\nnone\n,,"),
            "Row 1: 1\nRow 2: 0\nRow 3: 2\nTotal: 3\n",
        )
        self.assertEqual(comma_count_rows.format_output(""), "Total: 0\n")

    def test_file_input_via_temporary_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("x,y,z\nplain\n,\n", encoding="utf-8")
            text = path.read_text(encoding="utf-8")
            self.assertEqual(comma_count_rows.count_commas(text), [2, 0, 1])
            self.assertEqual(
                comma_count_rows.format_output(text),
                "Row 1: 2\nRow 2: 0\nRow 3: 1\nTotal: 3\n",
            )

    def test_parser_defaults(self):
        parser = comma_count_rows.build_parser()
        args = parser.parse_args(["a,b"])
        self.assertEqual(args.text, "a,b")
        self.assertEqual(args.file, None)
        args = parser.parse_args(["--file", "input.txt"])
        self.assertEqual(args.file, "input.txt")
        self.assertEqual(args.text, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
