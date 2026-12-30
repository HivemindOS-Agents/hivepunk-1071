"""Count '*' characters per row.

Offline tool: reads literal text or a file, counts '*' in each row,
and prints one count per row followed by the total.
"""
import argparse
import sys
from pathlib import Path


def count_asterisks(row):
    return row.count("*")


def count_rows(rows):
    return [count_asterisks(row) for row in rows]


def split_rows(text):
    if text == "":
        return []
    return text.splitlines()


def format_output(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append("row " + str(index) + ": " + str(count))
    lines.append("total: " + str(sum(counts)))
    return "\n".join(lines)


def read_file_rows(path):
    text = Path(path).read_text(encoding="utf-8")
    return split_rows(text)


def build_parser():
    parser = argparse.ArgumentParser(description="Count '*' characters per row.")
    parser.add_argument("text", nargs="?", default=None, help="Literal text to count (may contain newlines).")
    parser.add_argument("--file", dest="file", default=None, help="Path to a text file to count.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None and args.text is not None:
        parser.error("give either text or --file, not both")
    if args.file is not None:
        try:
            rows = read_file_rows(args.file)
        except OSError as exc:
            print("error: " + str(exc), file=sys.stderr)
            return 1
    elif args.text is not None:
        rows = split_rows(args.text)
    else:
        parser.error("give text or --file")
    counts = count_rows(rows)
    print(format_output(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
