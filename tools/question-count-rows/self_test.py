import tempfile
import unittest
from pathlib import Path

from question_count_rows import count_question_per_row, count_questions_rows, format_output, read_rows_from_file, total_questions


class QuestionCountRowsTests(unittest.TestCase):
    def test_inline_string_samples(self):
        rows = ['What?', 'Really? Yes?', 'No question', '???', '', 'a?b?c']
        self.assertEqual(count_questions_rows(rows), [1, 2, 0, 3, 0, 2])
        self.assertEqual(total_questions(rows), 8)
        self.assertEqual(count_question_per_row('What? Really?'), 2)
        self.assertEqual(count_question_per_row(''), 0)

    def test_format_output(self):
        rows = ['What?', 'No question', '??']
        self.assertEqual(format_output(rows), 'Row 1: 1\nRow 2: 0\nRow 3: 2\nTotal: 3\n')
        self.assertEqual(format_output([]), 'Total: 0\n')

    def test_temporary_file(self):
        rows = ['First?', 'Second line', 'Third??']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.txt'
            path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
            read_back = read_rows_from_file(str(path))
        self.assertEqual(read_back, rows)
        self.assertEqual(count_questions_rows(read_back), [1, 0, 2])
        self.assertEqual(total_questions(read_back), 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
