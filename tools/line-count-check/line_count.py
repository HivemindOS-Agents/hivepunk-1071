#!/usr/bin/env python3
"""Count lines, words, and characters in a text file (stdlib only).

Definitions:
  lines = 0 for empty text, otherwise len(text.splitlines())
          (a final line without a trailing newline still counts)
  words = len(text.split())
  chars = len(text) including newlines and spaces, as decoded text

Behavior:
  missing file: count_file raises FileNotFoundError; CLI exits 2
  empty file:   lines=0 words=0 chars=0
  directory:    count_file raises IsADirectoryError; CLI exits 2
"""
import sys
from pathlib import Path


def count_text(text):
    lines = 0 if text == "" else len(text.splitlines())
    return {"lines": lines, "words": len(text.split()), "chars": len(text)}


def count_file(path):
    p = Path(path)
    # read_text raises FileNotFoundError for missing, IsADirectoryError for dirs
    text = p.read_text(encoding="utf-8")
    return count_text(text)


def format_counts(counts):
    return f"lines={counts['lines']} words={counts['words']} chars={counts['chars']}"


def main(argv):
    if len(argv) != 2:
        print(f"usage: {argv[0]} <text-file>", file=sys.stderr)
        return 2
    try:
        counts = count_file(argv[1])
    except FileNotFoundError:
        print(f"error: file not found: {argv[1]}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: is a directory: {argv[1]}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"error: not valid UTF-8 text: {argv[1]}: {exc}", file=sys.stderr)
        return 2
    print(format_counts(counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
