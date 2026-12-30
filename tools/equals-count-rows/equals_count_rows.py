"""Count '=' characters per row in text or a file."""
import argparse
import sys
from pathlib import Path


def count_equals_per_row(text):
    """Return a list with the number of '=' in each row of text."""
    return [row.count('=') for row in text.splitlines()]


def total_equals(counts):
    """Return the sum of per-row counts."""
    return sum(counts)


def format_report(text):
    """Return per-row counts and total as one string."""
    counts = count_equals_per_row(text)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {total_equals(counts)}")
    return "\n".join(lines) + "\n"


def read_input(text, file_arg):
    """Return input text from a file path or literal text."""
    if file_arg is not None:
        return Path(file_arg).read_text(encoding="utf-8")
    if text is not None:
        return text
    return sys.stdin.read()


def build_parser():
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(description="Count '=' per row.")
    parser.add_argument("text", nargs="?", default=None, help="Literal text to count. If omitted, reads standard input.")
    parser.add_argument("--file", dest="file", default=None, help="Read text from this file instead of literal text.")
    return parser


def main(argv=None):
    """Run the counter and print per-row counts plus total."""
    parser = build_parser()
    args = parser.parse_args(argv)
    text = read_input(args.text, args.file)
    sys.stdout.write(format_report(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
