"""Count semicolons per row in text."""

import argparse
import sys
from pathlib import Path


def count_semicolons_per_row(text):
    """Return a list with the number of ';' characters in each row."""
    rows = text.splitlines()
    return [row.count(";") for row in rows]


def summarise(text):
    """Return (per-row counts, total) for text."""
    counts = count_semicolons_per_row(text)
    return counts, sum(counts)


def format_report(text):
    """Format per-row counts and the total as text."""
    counts, total = summarise(text)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {total}")
    return "\n".join(lines) + "\n"


def read_input(text, file_path):
    """Return literal text, or file content if file_path is given."""
    if file_path is not None:
        return Path(file_path).read_text(encoding="utf-8")
    return text


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Count ';' per row.")
    parser.add_argument("text", nargs="?", default="", help="Literal text to count.")
    parser.add_argument("--file", dest="file", default=None, help="Read text from this file instead.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    text = read_input(args.text, args.file)
    sys.stdout.write(format_report(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
