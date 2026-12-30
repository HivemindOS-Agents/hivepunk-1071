"""Count '+' characters per row in text."""
import argparse
import sys
from pathlib import Path


def count_plus_per_row(text):
    return [row.count("+") for row in text.splitlines()]


def format_counts(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(str(index) + ": " + str(count))
    lines.append("total: " + str(sum(counts)))
    return "\n".join(lines) + "\n"


def count_text(text):
    return format_counts(count_plus_per_row(text))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count '+' characters per row.")
    parser.add_argument("text", nargs="?", help="literal text to count")
    parser.add_argument("--file", help="path to a text file to count")
    args = parser.parse_args(argv)
    if args.file is not None:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    else:
        parser.error("provide literal text or --file PATH")
    sys.stdout.write(count_text(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
