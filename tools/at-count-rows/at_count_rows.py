import argparse
import sys
from pathlib import Path


def count_at_per_row(rows):
    return [row.count("@") for row in rows]


def count_at_in_text(text):
    return count_at_per_row(text.splitlines())


def rows_from_file(path):
    return Path(path).read_text(encoding="utf-8").splitlines()


def format_counts(rows):
    counts = count_at_per_row(rows)
    lines = [f"{index}: {count}" for index, count in enumerate(counts, start=1)]
    lines.append(f"total: {sum(counts)}")
    return "\n".join(lines) + "\n"


def run_cli(argv=None):
    parser = argparse.ArgumentParser(description="Count '@' characters per row.")
    parser.add_argument("--file", metavar="PATH", help="read rows from PATH instead of literal text")
    parser.add_argument("rows", nargs="*", help="literal rows to count")
    args = parser.parse_args(argv)
    if args.file:
        if args.rows:
            parser.error("pass either --file or literal rows, not both")
        rows = rows_from_file(args.file)
    else:
        rows = list(args.rows)
    sys.stdout.write(format_counts(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(run_cli())
