#!/usr/bin/env python3
"""Count colons in a text file (stdlib only)."""
import sys
from pathlib import Path


def count_colons(text):
    return text.count(":")


def main(argv):
    if len(argv) != 2:
        print(f"Usage: {argv[0]} <file>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="strict")
    print(count_colons(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
