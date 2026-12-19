"""Count non-empty paragraphs separated by blank lines (stdlib only)."""
import sys
from pathlib import Path


def count_paragraphs(text):
    """Return number of blocks of consecutive non-blank lines."""
    count = 0
    in_paragraph = False
    for line in text.splitlines():
        if line.strip():
            if not in_paragraph:
                count += 1
                in_paragraph = True
        else:
            in_paragraph = False
    return count


def main(argv):
    if len(argv) != 2:
        print("usage: python paragraph_count.py <file>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read file: {exc}", file=sys.stderr)
        return 2
    print(count_paragraphs(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
