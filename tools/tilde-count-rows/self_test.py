import tempfile
import unittest
from os.path import join

from tilde_count_rows import count_rows, count_tildes, format_output, load_rows_from_file, resolve_rows, total_tildes


class TildeCountRowsTest(unittest.TestCase):
    def test_count_tildes(self):
        self.assertEqual(count_tildes("a~b~~c"), 3)
        self.assertEqual(count_tildes("plain"), 0)
        self.assertEqual(count_tildes(""), 0)
        self.assertEqual(count_tildes("~"), 1)

    def test_count_rows_and_total(self):
        rows = ["~", "a~b", "plain", "~~~"]
        self.assertEqual(count_rows(rows), [1, 1, 0, 3])
        self.assertEqual(total_tildes(rows), 5)
        self.assertEqual(total_tildes([]), 0)

    def test_format_output(self):
        self.assertEqual(format_output(["~a", "bb"]), "row 1: 1\nrow 2: 0\ntotal: 1\n")
        self.assertEqual(format_output([]), "total: 0\n")

    def test_resolve_rows_cli(self):
        self.assertEqual(resolve_rows(["~x", "y"], None), ["~x", "y"])

    def test_file_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = join(tmp, "rows.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("~one\ntwo~~\nplain\n")
            rows = load_rows_from_file(path)
            self.assertEqual(rows, ["~one", "two~~", "plain"])
            self.assertEqual(resolve_rows(["ignored"], path), rows)
            self.assertEqual(count_rows(rows), [1, 2, 0])
            self.assertEqual(total_tildes(rows), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
