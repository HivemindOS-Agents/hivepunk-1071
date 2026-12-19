"""Count sentences by terminal punctuation (. ! ?) in text files.

Stdlib only. Each occurrence of '.', '!' or '?' counts as one,
so 'Wow...' counts as 3 and 'Wow!!' counts as 2. This is a
simple punctuation count, not a parser: abbreviations such as
'e.g.' will be counted by their periods.
"""
import sys

TERMINAL_PUNCTUATION = ".!?"


def count_sentences(text):
    """Return the number of terminal punctuation characters in text."""
    return sum(1 for ch in text if ch in TERMINAL_PUNCTUATION)


def count_file(path):
    """Read path as UTF-8 (replacing undecodable bytes) and count."""
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return count_sentences(handle.read())


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("usage: sentence_count.py <file> [file ...]", file=sys.stderr)
        return 2
    for path in args:
        try:
            count = count_file(path)
        except FileNotFoundError:
            print(f"error: file not found: {path}", file=sys.stderr)
            return 2
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        print(f"{path}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
