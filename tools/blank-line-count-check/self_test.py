#!/usr/bin/env python3
"""Self-test for blank_lines.py. Creates its own fixtures in a temp dir.
Run from inside the tool folder: python3 self_test.py
Exits 0 only when every check passes."""
import subprocess
import sys
import tempfile
from pathlib import Path

from blank_lines import count_file, count_lines

HERE = Path(__file__).resolve().parent


def run_cli(path):
    return subprocess.run(
        [sys.executable, str(HERE / "blank_lines.py"), str(path)],
        capture_output=True, text=True, cwd=str(HERE),
    )


def main():
    failures = []

    def check(name, got, want):
        if got != want:
            failures.append(f"{name}: got {got!r}, want {want!r}")
        else:
            print(f"ok: {name}")

    check("pure empty", count_lines(""), {"total": 0, "blank": 0, "non_blank": 0})
    check("single non-blank", count_lines("hello"), {"total": 1, "blank": 0, "non_blank": 1})
    check("trailing newline", count_lines("hello\n"), {"total": 1, "blank": 0, "non_blank": 1})
    check("one blank line", count_lines("\n"), {"total": 1, "blank": 1, "non_blank": 0})
    check(
        "mixed blank and whitespace",
        count_lines("a\n\n  \nb\n\t\n"),
        {"total": 5, "blank": 3, "non_blank": 2},
    )
    check("no final newline", count_lines("a\n\nb"), {"total": 3, "blank": 1, "non_blank": 2})

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        empty = tmp / "empty.txt"
        empty.write_text("", encoding="utf-8")
        check("empty file", count_file(empty), {"total": 0, "blank": 0, "non_blank": 0})

        mixed = tmp / "mixed.txt"
        mixed.write_text("one\n\ntwo\n   \n", encoding="utf-8")
        check("mixed file", count_file(mixed), {"total": 4, "blank": 2, "non_blank": 2})

        result = run_cli(mixed)
        check("cli mixed exit", result.returncode, 0)
        check("cli mixed stdout", result.stdout, "total: 4\nblank: 2\nnon_blank: 2\n")

        result_empty = run_cli(empty)
        check("cli empty exit", result_empty.returncode, 0)
        check("cli empty stdout", result_empty.stdout, "total: 0\nblank: 0\nnon_blank: 0\n")

        missing = tmp / "does-not-exist.txt"
        try:
            count_file(missing)
            failures.append("missing file: count_file did not raise")
        except FileNotFoundError:
            print("ok: missing file raises")
        result_missing = run_cli(missing)
        check("cli missing exit", result_missing.returncode, 2)
        check("cli missing stdout empty", result_missing.stdout, "")
        if "error:" not in result_missing.stderr:
            failures.append(f"cli missing stderr lacks error: {result_missing.stderr!r}")
        else:
            print("ok: cli missing stderr has error")

        result_dir = run_cli(tmp)
        check("cli directory exit", result_dir.returncode, 2)

        result_noargs = subprocess.run(
            [sys.executable, str(HERE / "blank_lines.py")],
            capture_output=True, text=True, cwd=str(HERE),
        )
        check("cli no args exit", result_noargs.returncode, 2)

    if failures:
        print("FAILURES:")
        for failure in failures:
            print(f" - {failure}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
