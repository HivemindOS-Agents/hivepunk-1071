#!/usr/bin/env python3
"""Self-test for hyphen_count.py: creates its own fixtures, runs the tool."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "hyphen_count.py"


def run_tool(target):
    return subprocess.run(
        [sys.executable, str(TOOL), str(target)],
        capture_output=True, text=True,
    )


def check(name, condition):
    print(f"{'PASS' if condition else 'FAIL'}: {name}")
    if not condition:
        raise SystemExit(1)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        f1 = tmp / "mixed.txt"
        f1.write_text("a-b--c\nno dash here\n---", encoding="utf-8")
        r = run_tool(f1)
        check("mixed file exit 0", r.returncode == 0)
        check("mixed file count is 6", r.stdout.strip() == "6")

        f2 = tmp / "none.txt"
        f2.write_text("plain words only", encoding="utf-8")
        r = run_tool(f2)
        check("no-hyphen file exit 0", r.returncode == 0)
        check("no-hyphen file count is 0", r.stdout.strip() == "0")

        f3 = tmp / "empty.txt"
        f3.write_text("", encoding="utf-8")
        r = run_tool(f3)
        check("empty file exit 0", r.returncode == 0)
        check("empty file count is 0", r.stdout.strip() == "0")

        r = run_tool(tmp / "missing.txt")
        check("missing file exit 2", r.returncode == 2)
        check("missing file prints error to stderr", "not found" in r.stderr)

        r = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        check("no argument exit 2", r.returncode == 2)

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
