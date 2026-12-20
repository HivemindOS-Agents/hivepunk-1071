#!/usr/bin/env python3
"""Self-test for percent_count.py.

Run alone from this folder:
    python self_test.py

Creates its own fixtures inside this folder, asserts counts and
empty/missing behaviour, cleans up, and exits 0 only if all checks pass.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from percent_count import count_percent_in_text, count_percent_in_file  # noqa: E402

FIXTURE_DIR = HERE / "_selftest_fixtures"


def run_cli(*args):
    result = subprocess.run(
        [sys.executable, str(HERE / "percent_count.py"), *[str(a) for a in args]],
        capture_output=True,
        text=True,
        cwd=str(HERE),
    )
    return result


def main():
    failures = []

    def check(name, actual, expected):
        if actual != expected:
            failures.append(f"{name}: expected {expected!r}, got {actual!r}")
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
        else:
            print(f"PASS {name}")

    # Pure-function checks
    check("count none", count_percent_in_text("hello world"), 0)
    check("count one", count_percent_in_text("100%"), 1)
    check("count multiple", count_percent_in_text("50% off, 25% more %"), 3)
    check("count empty string", count_percent_in_text(""), 0)
    check("count adjacent", count_percent_in_text("%%%"), 3)

    FIXTURE_DIR.mkdir(exist_ok=True)
    try:
        # File fixtures inside this folder
        f_counts = FIXTURE_DIR / "counts.txt"
        f_counts.write_text("50% and 50% = 100%? no, 2%", encoding="utf-8")
        check("file count", count_percent_in_file(f_counts), 3)

        f_empty = FIXTURE_DIR / "empty.txt"
        f_empty.write_text("", encoding="utf-8")
        check("empty file count", count_percent_in_file(f_empty), 0)

        f_no_percent = FIXTURE_DIR / "plain.txt"
        f_no_percent.write_text("no percent signs here!", encoding="utf-8")
        check("no-percent file count", count_percent_in_file(f_no_percent), 0)

        # CLI checks
        r = run_cli(f_counts)
        check("cli count exit", r.returncode, 0)
        check("cli count output", r.stdout.strip(), "3")

        r = run_cli(f_empty)
        check("cli empty exit", r.returncode, 0)
        check("cli empty output", r.stdout.strip(), "0")

        r = run_cli(FIXTURE_DIR / "does_not_exist.txt")
        check("cli missing exit", r.returncode, 2)
        check("cli missing stdout empty", r.stdout.strip(), "")

        r = run_cli()
        check("cli no-arg exit", r.returncode, 2)
    finally:
        for p in sorted(FIXTURE_DIR.iterdir(), reverse=True):
            if p.is_file():
                p.unlink()
        FIXTURE_DIR.rmdir()

    if failures:
        print(f"{len(failures)} check(s) failed")
        return 1
    print("All checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
