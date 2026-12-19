#!/usr/bin/env python3
"""Self-test for period_count.py. Creates its own fixtures in a temp dir."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "period_count.py"


def run(args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def check(label, actual, expected):
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"
    print(f"ok: {label}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cases = [
            ("empty", "", 0),
            ("no-periods", "hello world\nno periods here", 0),
            ("one-period", "end.", 1),
            ("three-periods", "a.b.c.", 3),
            ("sentence", "One. Two. Three!", 2),
            ("only-periods", "...", 3),
            ("decimal", "3.14 and 1.5", 2),
        ]
        for name, content, expected in cases:
            p = tmp / f"{name}.txt"
            p.write_text(content, encoding="utf-8")
            r = run([str(p)])
            check(f"{name} exit", r.returncode, 0)
            check(f"{name} count", r.stdout.strip(), str(expected))
        missing = tmp / "missing.txt"
        r = run([str(missing)])
        check("missing exit", r.returncode, 2)
        check("missing stdout empty", r.stdout.strip(), "")
        r = run([])
        check("no-args exit", r.returncode, 2)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
