#!/usr/bin/env python3
"""Self-test for line_count.py. Creates its own fixtures; no network."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import line_count  # noqa: E402


def check(label, actual, expected):
    assert actual == expected, f"{label}: got {actual!r}, expected {expected!r}"
    print(f"ok: {label}")


def main():
    # Unit: count_text on known strings
    check("empty text", line_count.count_text(""), {"lines": 0, "words": 0, "chars": 0})
    check("two lines", line_count.count_text("hello world\nfoo bar baz\n"),
          {"lines": 2, "words": 5, "chars": 24})
    check("no trailing newline", line_count.count_text("a b"),
          {"lines": 1, "words": 2, "chars": 3})
    check("blank lines", line_count.count_text("\n\n"),
          {"lines": 2, "words": 0, "chars": 2})
    check("format", line_count.format_counts({"lines": 2, "words": 5, "chars": 24}),
          "lines=2 words=5 chars=24")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # File fixture created by this test
        fixture = tmp / "fixture.txt"
        fixture.write_text("hello world\nfoo bar baz\n", encoding="utf-8")
        check("count_file fixture", line_count.count_file(fixture),
              {"lines": 2, "words": 5, "chars": 24})

        empty = tmp / "empty.txt"
        empty.write_text("", encoding="utf-8")
        check("count_file empty", line_count.count_file(empty),
              {"lines": 0, "words": 0, "chars": 0})

        # Missing file behaviour
        missing = tmp / "does-not-exist.txt"
        try:
            line_count.count_file(missing)
        except FileNotFoundError:
            print("ok: missing raises FileNotFoundError")
        else:
            raise AssertionError("missing file should raise FileNotFoundError")

        # CLI on fixture
        proc = subprocess.run(
            [sys.executable, str(HERE / "line_count.py"), str(fixture)],
            capture_output=True, text=True)
        check("cli exit", proc.returncode, 0)
        check("cli output", proc.stdout.strip(), "lines=2 words=5 chars=24")

        # CLI on missing file exits 2
        proc = subprocess.run(
            [sys.executable, str(HERE / "line_count.py"), str(missing)],
            capture_output=True, text=True)
        check("cli missing exit", proc.returncode, 2)
        assert "file not found" in proc.stderr, proc.stderr
        print("ok: cli missing stderr")

        # CLI with no argument exits 2
        proc = subprocess.run(
            [sys.executable, str(HERE / "line_count.py")],
            capture_output=True, text=True)
        check("cli no-arg exit", proc.returncode, 2)

    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
