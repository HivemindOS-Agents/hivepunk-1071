#!/usr/bin/env python3
"""Count total, blank and non-blank lines in a text file.

Stdlib only. A blank line is empty or whitespace-only (line.strip() == "").
Total lines are counted with str.splitlines(): a final line without a
trailing newline still counts, an empty file has 0 lines.

Usage: python3 blank_lines.py <path>
Prints to stdout:
  total: <int>
  blank: <int>
  non_blank: <int>

Exit codes:
  0 - success (including an empty file, which reports zeros)
  2 - missing file, directory, unreadable file, or wrong arguments
"""
import sys
from pathlib import Path


def count_lines(text):
    lines = text.splitlines()
    total = len(lines)
    blank = sum(1 for line in lines if line.strip() == "")
    return {"total": total, "blank": blank, "non_blank": total - blank}


def count_file(path):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"no such file: {path}")
    if p.is_dir():
        raise IsADirectoryError(f"is a directory: {path}")
    return count_lines(p.read_text(encoding="utf-8"))


def main(argv):
    if len(argv) != 2:
        print("usage: python3 blank_lines.py <path>", file=sys.stderr)
        return 2
    try:
        counts = count_file(argv[1])
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except IsADirectoryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"error: not valid UTF-8 text: {exc}", file=sys.stderr)
        return 2
    print(f"total: {counts['total']}")
    print(f"blank: {counts['blank']}")
    print(f"non_blank: {counts['non_blank']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
