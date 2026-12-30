"""Count '/' characters per row."""
import argparse
import sys
from argparse import ArgumentParser
from pathlib import Path


def count_slash_in_row(row):
    return row.count("/")


def count_slash_per_row(rows):
    return [count_slash_in_row(row) for row in rows]


def total_slashes(rows):
    return sum(count_slash_per_row(rows))


def read_rows_from_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return text.splitlines()


def format_output(rows):
    counts = count_slash_per_row(rows)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"{index}: {count}")
    lines.append(f"total: {sum(counts)}")
    return "\n".join(lines) + "\n"


def parse_args(argv=None):
    parser = ArgumentParser(description="Count '/' per row.")
    parser.add_argument("rows", nargs="*", help="Literal rows to count.")
    parser.add_argument("--file", dest="file", default=None, help="Read rows from this file.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.file is not None:
        rows = read_rows_from_file(args.file)
    else:
        rows = list(args.rows)
    sys.stdout.write(format_output(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
