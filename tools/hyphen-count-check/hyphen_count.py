#!/usr/bin/env python3
"""Count hyphens in a text file (stdlib only).

Usage: python3 hyphen_count.py <file>
Prints the number of '-' characters in the file as a single integer.
Exit codes: 0 on success, 2 on missing file, usage error, or read error.
Empty file: prints 0 and exits 0.
"""
import sys
from pathlib import Path


def count_hyphens(text):
    return text.count("-")


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 hyphen_count.py <file>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Error: cannot read file: {exc}", file=sys.stderr)
        return 2
    print(count_hyphens(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
