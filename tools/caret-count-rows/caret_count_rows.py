import argparse
import pathlib


def count_carets_per_row(text):
    return [row.count('^') for row in text.splitlines()]


def count_carets(text):
    return text.count('^')


def count_carets_in_file(path):
    text = pathlib.Path(path).read_text(encoding='utf-8')
    return count_carets_per_row(text), count_carets(text)


def format_output(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append('row ' + str(index) + ': ' + str(count))
    lines.append('total: ' + str(sum(counts)))
    return '\n'.join(lines)


def build_parser():
    parser = argparse.ArgumentParser(description="Count '^' characters per row.")
    parser.add_argument('text', nargs='?', default='', help='Literal text to count (ignored if --file is given).')
    parser.add_argument('--file', dest='file', default=None, help='Read rows from this file instead of literal text.')
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        counts, _total = count_carets_in_file(args.file)
    else:
        counts = count_carets_per_row(args.text)
    print(format_output(counts))
    return 0


if __name__ == '__main__':
    main()
