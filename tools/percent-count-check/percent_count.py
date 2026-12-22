#!/usr/bin/env python3
"""Count '%' characters in text or files (stdlib only)."""
import sys
import pathlib


def count_percent(text):
    return text.count('%')


count_percent_in_text = count_percent


def count_percent_in_file(path):
    return count_percent(pathlib.Path(path).read_text(encoding='utf-8'))


def main(argv):
    if not argv:
        sys.stderr.write('usage: percent_count.py <file> ...\n')
        return 2
    for name in argv:
        path = pathlib.Path(name)
        if not path.is_file():
            sys.stderr.write('percent_count: file not found: ' + str(name) + '\n')
            return 2
        print(count_percent_in_file(path))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
