"""Count '!' characters per row."""
import argparse
import sys
from pathlib import Path


def count_exclamation(text):
    """Return number of '!' in text."""
    return text.count("!")


def count_exclamation_per_row(rows):
    """Return list of '!' counts, one per row."""
    return [count_exclamation(row) for row in rows]


def total_exclamation(rows):
    """Return total '!' across all rows."""
    return sum(count_exclamation_per_row(rows))


def read_rows_file(path):
    """Read rows from a text file, split on lines."""
    text = Path(path).read_text(encoding="utf-8")
    return text.splitlines()


def format_report(rows):
    """Format per-row counts and total."""
    counts = count_exclamation_per_row(rows)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {sum(counts)}")
    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(description="Count '!' per row.")
    parser.add_argument("rows", nargs="*", help="Literal rows to count.")
    parser.add_argument("--file", dest="file", default=None, help="Text file with one row per line.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        if args.rows:
            parser.error("provide rows or --file, not both")
        rows = read_rows_file(args.file)
    else:
        rows = list(args.rows)
    sys.stdout.write(format_report(rows) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
