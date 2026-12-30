from argparse import ArgumentParser
import sys
from pathlib import Path


def count_ampersands_in_row(row):
    return row.count("&")


def count_ampersands(text):
    return [count_ampersands_in_row(row) for row in text.splitlines()]


def total_ampersands(counts):
    return sum(counts)


def format_report(counts):
    lines = []
    for index, count in enumerate(counts, start=1):
        lines.append("row " + str(index) + ": " + str(count))
    lines.append("total: " + str(total_ampersands(counts)))
    return "\n".join(lines)


def build_parser():
    parser = ArgumentParser(description="Count '&' characters per row.")
    parser.add_argument("text", nargs="?", default=None, help="Literal text to count. Rows are split on newlines.")
    parser.add_argument("--file", dest="file", default=None, help="Read text from this file instead of literal text.")
    return parser


def run_cli(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is not None:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    else:
        parser.error("provide literal text or --file")
        return 2
    counts = count_ampersands(text)
    sys.stdout.write(format_report(counts) + "\n")
    return 0


if __name__ == "__main__":
    run_cli()
