import pathlib
import tempfile
import unittest

import caret_count_rows


class CaretCountRowsTest(unittest.TestCase):
    def test_counts_per_row(self):
        self.assertEqual(caret_count_rows.count_carets_per_row('^^^\n^\nno caret\n'), [3, 1, 0])

    def test_total(self):
        self.assertEqual(caret_count_rows.count_carets('a^b\n^^\n'), 3)
        self.assertEqual(caret_count_rows.count_carets(''), 0)

    def test_empty_and_single_row(self):
        self.assertEqual(caret_count_rows.count_carets_per_row(''), [])
        self.assertEqual(caret_count_rows.count_carets_per_row('^^'), [2])
        self.assertEqual(caret_count_rows.count_carets_per_row('\n'), [0])

    def test_rows_preserve_blank_lines(self):
        self.assertEqual(caret_count_rows.count_carets_per_row('^\n\n^^'), [1, 0, 2])

    def test_format_output(self):
        self.assertEqual(caret_count_rows.format_output([3, 1, 0]), 'row 1: 3\nrow 2: 1\nrow 3: 0\ntotal: 4')
        self.assertEqual(caret_count_rows.format_output([]), 'total: 0')

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'rows.txt'
            path.write_text('^^\nnone\n^ ^\n', encoding='utf-8')
            counts, total = caret_count_rows.count_carets_in_file(path)
        self.assertEqual(counts, [2, 0, 2])
        self.assertEqual(total, 4)


if __name__ == '__main__':
    unittest.main(verbosity=2)
