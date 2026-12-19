#!/usr/bin/env python3
"""Count periods ('.') in a text file. Stdlib-only."""
import sys
from pathlib import Path


def count_periods(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return text.count(".")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: python3 period_count.py <file>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2
    print(count_periods(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
