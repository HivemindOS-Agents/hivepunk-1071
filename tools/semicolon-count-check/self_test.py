#!/usr/bin/env python3
"""Self-test: creates its own fixtures, runs the tool, asserts behavior."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "semicolon_count.py"


def run(path):
    return subprocess.run(
        [sys.executable, str(TOOL), str(path)],
        capture_output=True, text=True,
    )


def check(label, proc, expected_code, expected_out=None):
    assert proc.returncode == expected_code, (label, proc.returncode, proc.stdout, proc.stderr)
    if expected_out is not None:
        assert proc.stdout.strip() == str(expected_out), (label, proc.stdout)
    print(f"ok: {label}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cases = [
            ("empty", "", 0),
            ("none", "plain text without any marker", 0),
            ("one", "a;b", 1),
            ("three", "a;b;c;d", 3),
            ("only", ";;;\n;\n", 4),
            ("mixed", "for i in range(3); print(i); done;", 3),
        ]
        for name, content, expected in cases:
            p = tmp / f"{name}.txt"
            p.write_text(content, encoding="utf-8")
            check(name, run(p), 0, expected)
        check("missing", run(tmp / "does-not-exist.txt"), 2)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
