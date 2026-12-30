import argparse
import sys
from pathlib import Path


def count_hashes_in_text(text):
    return [line.count("#") for line in text.splitlines()]


def count_hashes_in_lines(lines):
    return [line.count("#") for line in lines]


def total_hashes(counts):
    return sum(counts)


def format_output(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"row {index}: {count}")
    lines.append(f"total: {total_hashes(counts)}")
    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(description="Count '#' characters per row.")
    parser.add_argument("text", nargs="?", default=None, help="Text to count; each line is a row.")
    parser.add_argument("--file", dest="file", default=None, help="Read text from this file instead of the text argument.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    else:
        parser.error("provide text or --file PATH")
    counts = count_hashes_in_text(text)
    print(format_output(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
