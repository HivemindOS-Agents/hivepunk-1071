#!/usr/bin/env python3
"""Count '%' characters in text or files (stdlib only)."""
import sys
from pathlib import Path


def count_percent(text):
    """Return the number of '%' characters in text."""
    return text.count('%')


# Alias kept so older callers importing the previous name still work.
count_percent_in_text = count_percent


def count_percent_in_file(path):
    """Read the file at path as UTF-8 and return its '%' count."""
    return count_percent(Path(path).read_text(encoding='utf-8'))


def main(argv):
    """Print the bare count for each file argument and return 0.

    With no file arguments, write one usage line to stderr and return 2.
    A missing file also writes one line to stderr and returns 2.
    """
    if not argv:
        sys.stderr.write('usage: percent_count.py <file> ...\n')
        return 2
    for name in argv:
        path = Path(name)
        if not path.is_file():
            sys.stderr.write('percent_count: file not found: ' + str(name) + '\n')
            return 2
        print(count_percent_in_file(path))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
