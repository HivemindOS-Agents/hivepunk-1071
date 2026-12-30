"""Count pipe characters ('|') per row in text or a file."""

import argparse
import sys
from pathlib import Path


def count_pipes(text):
    """Return a list with the number of '|' characters in each row.

    Rows are split with str.splitlines(), so a trailing newline does
    not create an extra final row. An empty string returns [].
    """
    return [row.count("|") for row in text.splitlines()]


def count_pipes_in_file(path):
    """Read a UTF-8 file and return pipe counts per row."""
    return count_pipes(Path(path).read_text(encoding="utf-8"))


def total_pipes(counts):
    """Return the sum of per-row pipe counts."""
    return sum(counts)


def format_report(counts):
    """Format per-row counts and the total as plain text."""
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append("row " + str(index) + ": " + str(count))
    lines.append("total: " + str(total_pipes(counts)))
    return "\n".join(lines) + "\n"


def build_parser():
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(description="Count '|' characters per row.")
    parser.add_argument("source", help="Literal text to count, or a file path when --file is given. Use '-' with --file to read standard input.")
    parser.add_argument("--file", action="store_true", help="Treat SOURCE as a file path instead of literal text.")
    return parser


def main(argv=None):
    """Run the CLI and return an exit code."""
    args = build_parser().parse_args(argv)
    if args.file:
        if args.source == "-":
            counts = count_pipes(sys.stdin.read())
        else:
            counts = count_pipes_in_file(args.source)
    else:
        counts = count_pipes(args.source)
    sys.stdout.write(format_report(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
