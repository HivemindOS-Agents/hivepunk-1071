"""Self-test: creates its own fixtures, runs the tool, asserts results."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "exclamation_count.py"


def run_tool(path):
    return subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)


def main():
    failures = []

    def check(name, condition):
        print(("PASS " if condition else "FAIL ") + name)
        if not condition:
            failures.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        f = tmp / "some.txt"
        f.write_text("Hello! Wow!! No mark here. End!", encoding="utf-8")
        r = run_tool(f)
        check("counts 4 exclamation marks", r.returncode == 0 and r.stdout.strip() == "4")

        f2 = tmp / "none.txt"
        f2.write_text("no marks at all", encoding="utf-8")
        r2 = run_tool(f2)
        check("counts 0 when none", r2.returncode == 0 and r2.stdout.strip() == "0")

        empty = tmp / "empty.txt"
        empty.write_text("", encoding="utf-8")
        r3 = run_tool(empty)
        check("empty file gives zero", r3.returncode == 0 and r3.stdout.strip() == "0")

        missing = tmp / "does-not-exist.txt"
        r4 = run_tool(missing)
        check("missing file exits 2", r4.returncode == 2)

        r5 = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        check("no argument exits 2", r5.returncode == 2)

    if failures:
        print(f"{len(failures)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
