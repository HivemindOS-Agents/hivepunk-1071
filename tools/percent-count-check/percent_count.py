#!/usr/bin/env python3
"""Count '%' characters in a text file (stdlib only).

Usage:
    python percent_count.py <path>

Behaviour:
    - Prints the number of '%' characters found in the file.
    - Empty file: prints 0, exits 0.
    - Missing file: prints an error to stderr, exits 2.
    - No argument: prints usage to stderr, exits 2.
"""
import sys
from pathlib import Path


def count_percent_in_text(text):
    """Return the number of '%' characters in text."""
    return text.count("%")


def count_percent_in_file(path):
    """Return the number of '%' characters in the file at path.

    Raises FileNotFoundError if the file does not exist.
    """
    text = Path(path).read_text(encoding="utf-8")
    return count_percent_in_text(text)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Usage: python percent_count.py <path>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2
    count = count_percent_in_file(path)
    print(count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
