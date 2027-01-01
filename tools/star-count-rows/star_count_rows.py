"""Count '*' characters per row in literal text or a file."""
import argparse
import sys
from pathlib import Path


def count_stars_in_row(row):
    return row.count("*")


def count_per_row(text):
    return [count_stars_in_row(row) for row in text.splitlines()]


def count_total(counts):
    return sum(counts)


def format_output(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {count_total(counts)}")
    return "\n".join(lines)


def run_cli():
    parser = argparse.ArgumentParser(description="Count '*' per row.")
    parser.add_argument("text", nargs="?", default=None, help="Literal text to count")
    parser.add_argument("--file", default=None, help="Path to a text file to count")
    args = parser.parse_args(sys.argv[1:])
    if args.file is not None:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    else:
        text = ""
    print(format_output(count_per_row(text)))


if __name__ == "__main__":
    run_cli()
