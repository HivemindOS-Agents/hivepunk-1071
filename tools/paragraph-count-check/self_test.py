"""Self-test: creates its own fixtures, runs tool via import and CLI."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paragraph_count


def check(label, actual, expected):
    if actual != expected:
        raise SystemExit(f"FAIL {label}: expected {expected!r}, got {actual!r}")
    print(f"ok {label}: {actual!r}")


def run_cli(path):
    script = Path(__file__).resolve().parent / "paragraph_count.py"
    return subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)


def main():
    check("empty text", paragraph_count.count_paragraphs(""), 0)
    check("blank only", paragraph_count.count_paragraphs("\n\n   \n"), 0)
    check("one paragraph multiline", paragraph_count.count_paragraphs("line one\nline two\n"), 1)
    check("two paragraphs", paragraph_count.count_paragraphs("first\n\nsecond\n"), 2)
    check("leading/trailing blanks", paragraph_count.count_paragraphs("\n\nhello\n\n\n"), 1)
    check("multiple blanks", paragraph_count.count_paragraphs("a\n\n\n\nb\n \nc\n\nd"), 4)
    check("spaces-only separator", paragraph_count.count_paragraphs("a\n   \nb"), 2)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        empty = td / "empty.txt"
        empty.write_text("", encoding="utf-8")
        result = run_cli(empty)
        check("empty file exit", result.returncode, 0)
        check("empty file output", result.stdout.strip(), "0")
        sample = td / "sample.txt"
        sample.write_text("para one\ncontinued\n\npara two\n\n\npara three\n", encoding="utf-8")
        result = run_cli(sample)
        check("sample file exit", result.returncode, 0)
        check("sample file output", result.stdout.strip(), "3")
        missing = td / "does-not-exist.txt"
        result = run_cli(missing)
        check("missing file exit", result.returncode, 2)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
