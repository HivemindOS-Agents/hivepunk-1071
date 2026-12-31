import argparse
import sys
from pathlib import Path


def count_tildes(row):
    return row.count("~")


def count_rows(rows):
    counts = []
    for row in rows:
        counts.append(count_tildes(row))
    return counts


def total_tildes(rows):
    total = 0
    for row in rows:
        total += count_tildes(row)
    return total


def load_rows_from_file(path):
    return Path(path).read_text(encoding="utf-8").splitlines()


def resolve_rows(cli_rows, file_path):
    if file_path:
        return load_rows_from_file(file_path)
    return list(cli_rows)


def format_output(rows):
    counts = count_rows(rows)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {total_tildes(rows)}")
    return "\n".join(lines) + "\n"


def build_parser():
    parser = argparse.ArgumentParser(description="Count '~' characters per row.")
    parser.add_argument("rows", nargs="*", help="Literal rows to count.")
    parser.add_argument("--file", dest="file", default=None, help="Read rows from this file instead.")
    return parser


def main(argv):
    parser = build_parser()
    args = parser.parse_args(argv)
    rows = resolve_rows(args.rows, args.file)
    sys.stdout.write(format_output(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
