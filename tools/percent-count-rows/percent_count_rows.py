"""Count '%' characters per row in literal text or a file."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional


def count_percent_per_row(text: str) -> List[int]:
    """Return the number of '%' characters in each row of text.

    The two-character placeholder sequence '%d' is not counted as a
    literal percent sign: a row consisting of only '%d' therefore
    counts as 0, while 'a%b%c' counts as 2 and '100%%' counts as 2.
    """
    return [row.replace("%d", "").count("%") for row in text.splitlines()]


def count_percent_in_file(path: str) -> List[int]:
    """Read a UTF-8 file and return '%' counts per row."""
    return count_percent_per_row(Path(path).read_text(encoding="utf-8"))


def format_output(counts: List[int]) -> str:
    """Format per-row counts and the total as plain text."""
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append("Row {}: {}".format(index, count))
    lines.append("Total: {}".format(sum(counts)))
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Count '%' per row.")
    parser.add_argument("--file", metavar="PATH", default=None, help="Read rows from this UTF-8 file instead of literal text.")
    parser.add_argument("text", nargs="*", help="Literal rows; each argument is one row.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        if args.text:
            parser.error("pass either --file or literal text, not both")
        counts = count_percent_in_file(args.file)
    elif args.text:
        counts = count_percent_per_row("\n".join(args.text))
    else:
        parser.error("pass literal text rows or --file PATH")
    sys.stdout.write(format_output(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
