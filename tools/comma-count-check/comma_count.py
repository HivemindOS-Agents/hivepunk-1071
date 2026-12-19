#!/usr/bin/env python3
# Count commas in a text file. Stdlib only.
import sys
from pathlib import Path

def count_commas(text):
    return text.count(',')

def main(argv):
    if len(argv) != 2:
        print('usage: python3 comma_count.py <file>', file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f'error: file not found: {argv[1]}', file=sys.stderr)
        return 2
    try:
        text = path.read_text(encoding='utf-8', errors='replace')
    except OSError as exc:
        print(f'error: cannot read file: {exc}', file=sys.stderr)
        return 2
    print(count_commas(text))
    return 0

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
