import argparse
import sys
from pathlib import Path


def count_commas(text):
    rows = []
    for line in text.splitlines():
        rows.append(line.count(","))
    return rows


def format_output(text):
    counts = count_commas(text)
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append(f"Row {index}: {count}")
    lines.append(f"Total: {sum(counts)}")
    return "\n".join(lines) + "\n"


def build_parser():
    parser = argparse.ArgumentParser(description="Count ',' characters per row.")
    parser.add_argument("text", nargs="?", default=None, help="Literal text to count (may contain newlines when quoted).")
    parser.add_argument("--file", dest="file", default=None, help="Read text from this file instead of literal text.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    else:
        parser.error("provide literal text or --file")
    sys.stdout.write(format_output(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
