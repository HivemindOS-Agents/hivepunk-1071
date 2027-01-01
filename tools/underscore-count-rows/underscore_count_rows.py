"""Count underscore characters per row.

Counting rules:
- Each input row is counted independently.
- Every '_' character in the row counts once.
- All other characters count zero.
- The total is the sum of the per-row counts.
"""

import argparse
import sys
from pathlib import Path


def count_underscores(row):
    """Return the number of '_' characters in one row."""
    return row.count("_")


def count_rows(rows):
    """Return a list of per-row underscore counts."""
    return [count_underscores(row) for row in rows]


def total_count(counts):
    """Return the sum of per-row counts."""
    return sum(counts)


def format_report(rows, counts):
    """Return the per-row and total report as text."""
    lines = []
    for index in range(len(rows)):
        lines.append("%d: %d" % (index + 1, counts[index]))
    lines.append("total: %d" % total_count(counts))
    return "\n".join(lines) + "\n"


def read_rows_from_file(path):
    """Read rows from a text file, one row per line."""
    text = Path(path).read_text(encoding="utf-8")
    return text.splitlines()


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Count '_' characters per row."
    )
    parser.add_argument(
        "--file",
        dest="file",
        default=None,
        help="read rows from this text file instead of CLI text",
    )
    parser.add_argument(
        "rows",
        nargs="*",
        help="literal rows to count",
    )
    return parser.parse_args(argv)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    args = parse_args(argv)
    if args.file is not None:
        rows = read_rows_from_file(args.file)
    else:
        rows = list(args.rows)
    counts = count_rows(rows)
    sys.stdout.write(format_report(rows, counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
