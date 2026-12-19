#!/usr/bin/env python3
"""Self-test for colon_count.py: creates its own fixtures, asserts counts."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "colon_count.py"


def run(path):
    return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)


def main():
    checks = 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # Empty file -> 0
        empty = tmp / "empty.txt"
        empty.write_text("", encoding="utf-8")
        r = run(empty)
        assert r.returncode == 0, r
        assert r.stdout.strip() == "0", r.stdout
        checks += 1
        # No colons -> 0
        plain = tmp / "plain.txt"
        plain.write_text("hello world", encoding="utf-8")
        r = run(plain)
        assert r.returncode == 0, r
        assert r.stdout.strip() == "0", r.stdout
        checks += 1
        # Known counts
        cases = {"a:b:c": 2, ":::": 3, "key: value: x\nline:2\n": 3, ":": 1}
        for i, (content, expected) in enumerate(cases.items()):
            f = tmp / f"case{i}.txt"
            f.write_text(content, encoding="utf-8")
            r = run(f)
            assert r.returncode == 0, r
            assert r.stdout.strip() == str(expected), (content, r.stdout)
            checks += 1
        # Missing file -> exit 2
        r = run(tmp / "missing.txt")
        assert r.returncode == 2, r
        checks += 1
        # Direct import check
        sys.path.insert(0, str(HERE))
        from colon_count import count_colons
        assert count_colons("::") == 2
        assert count_colons("") == 0
        checks += 1
    print(f"self_test: {checks} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
