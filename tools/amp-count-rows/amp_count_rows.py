"""Count '&' characters per row.

Rows come from literal command-line arguments or from a text file
 (--file). Output is one line per row plus a total line.
"""

import argparse
import sys
from pathlib import Path


def count_amp(row):
    return row.count("&")


def count_rows(rows):
    return [count_amp(row) for row in rows]


def total_count(rows):
    return sum(count_rows(rows))


def format_output(rows):
    lines = []
    for index, row in enumerate(rows, start=1):
        lines.append("Row " + str(index) + ": " + str(count_amp(row)))
    lines.append("Total: " + str(total_count(rows)))
    return "\n".join(lines) + "\n"


def rows_from_file(path):
    return Path(path).read_text(encoding="utf-8").splitlines()


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Count '&' per row.")
    parser.add_argument("--file", dest="file", default=None, help="text file with one row per line")
    parser.add_argument("rows", nargs="*", help="literal rows to count")
    return parser.parse_args(argv)


def resolve_rows(args):
    if args.file is not None:
        return rows_from_file(args.file)
    return list(args.rows)


def run(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    args = parse_args(argv)
    return format_output(resolve_rows(args))
