#!/usr/bin/env python3
"""Count semicolons in a text file (stdlib only)."""
import sys
from pathlib import Path


def count_semicolons(text):
    return text.count(";")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: semicolon_count.py <file>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    print(count_semicolons(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
