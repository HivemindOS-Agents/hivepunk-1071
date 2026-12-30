import argparse
import sys
from pathlib import Path


def count_question_per_row(row):
    return row.count('?')


def count_questions_rows(rows):
    return [count_question_per_row(row) for row in rows]


def total_questions(rows):
    return sum(count_questions_rows(rows))


def format_output(rows):
    counts = count_questions_rows(rows)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f'Row {index}: {count}')
    lines.append(f'Total: {sum(counts)}')
    return '\n'.join(lines) + '\n'


def read_rows_from_file(path):
    return Path(path).read_text(encoding='utf-8').splitlines()


def build_parser():
    parser = argparse.ArgumentParser(description='Count ? per row.')
    parser.add_argument('--file', dest='file', default=None, help='Read rows from this file instead of literal text.')
    parser.add_argument('text', nargs='*', help='Literal rows to count.')
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        rows = read_rows_from_file(args.file)
    elif args.text:
        rows = list(args.text)
    else:
        parser.print_usage(sys.stderr)
        return 2
    sys.stdout.write(format_output(rows))
    return 0
