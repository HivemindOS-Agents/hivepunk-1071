#!/usr/bin/env python3
"""Self-test for folder-alone-runner.py: temp fixture folders only.

Creates passing / failing / slow / empty fixture folders in a
TemporaryDirectory and checks the runner API and CLI against them.
Never touches real tool folders. No network.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from folder_alone_runner import run_folder, tail_lines, discover_tools  # noqa: E402

RUNNER = HERE / "folder-alone-runner.py"

PASSING = "print('fixture hello')\nprint('PASS')\n"
FAILING = "import sys\nprint('boom detail')\nsys.exit(3)\n"
SLOW = "import time\nprint('starting', flush=True)\ntime.sleep(30)\nprint('done')\n"
MANY = "".join("print('line%d')" % i + "\n" for i in range(50)) + "print('PASS')\n"


def write(folder, text):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "self_test.py").write_text(text)
    return folder


def run_cli(*args):
    return subprocess.run([sys.executable, str(RUNNER), *args], cwd=str(HERE),
                            capture_output=True, text=True, timeout=60)


def main():
    # tail helper
    assert tail_lines("a\nb\nc", 2) == "b\nc"
    assert tail_lines("a\nb", 0) == ""
    assert tail_lines("", 5) == ""
    assert tail_lines("a\nb", 99) == "a\nb"

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = write(root / "good-tool", PASSING)
        bad = write(root / "bad-tool", FAILING)
        slow = write(root / "slow-tool", SLOW)
        many = write(root / "many-tool", MANY)
        empty = root / "empty-tool"; empty.mkdir()
        (root / "not-a-tool").mkdir()

        # API: passing folder
        r = run_folder(good, timeout=10, tail=20)
        assert r["status"] == "PASS" and r["exit_code"] == 0, r
        assert "fixture hello" in r["output"], r
        assert r["timed_out"] is False

        # API: failing folder keeps its exit code and tail
        r = run_folder(bad, timeout=10, tail=20)
        assert r["status"] == "FAIL" and r["exit_code"] == 3, r
        assert "boom detail" in r["output"], r

        # API: timeout
        r = run_folder(slow, timeout=1, tail=20)
        assert r["status"] == "TIMEOUT" and r["exit_code"] is None and r["timed_out"] is True, r

        # API: missing self_test.py and missing folder -> FAIL, no crash
        r = run_folder(empty, timeout=10)
        assert r["status"] == "FAIL" and "no self_test.py" in r["output"], r
        r = run_folder(root / "ghost", timeout=10)
        assert r["status"] == "FAIL" and "not a directory" in r["output"], r

        # API: tail truncation drops head lines
        r = run_folder(many, timeout=10, tail=3)
        assert r["status"] == "PASS" and "line49" in r["output"] and "line0" not in r["output"], r

        # cwd must be the folder itself: fixture records its cwd
        probe = write(root / "cwd-tool", "import os\nprint(os.getcwd())\n")
        r = run_folder(probe, timeout=10)
        assert str(probe.resolve()) in r["output"] or str(probe) in r["output"], r

        # discover_tools: only dirs with self_test.py, sorted
        found = discover_tools(root)
        assert [d.name for d in found] == sorted(d.name for d in found)
        assert {d.name for d in found} == {"good-tool", "bad-tool", "slow-tool", "many-tool", "cwd-tool"}, found
        assert discover_tools(root / "nope") == []

        # CLI: all passing -> exit 0, summary line
        p = run_cli(str(good))
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "PASS" in p.stdout and "passed=1 failed=0 total=1" in p.stdout, p.stdout

        # CLI: one failing -> exit 1, both reported
        p = run_cli(str(good), str(bad))
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert "passed=1 failed=1 total=2" in p.stdout, p.stdout
        assert "FAIL" in p.stdout and "boom detail" in p.stdout, p.stdout

        # CLI: --json shape
        p = run_cli("--json", str(good), str(bad))
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["passed"] == 1 and obj["failed"] == 1 and len(obj["results"]) == 2, obj
        assert obj["results"][1]["exit_code"] == 3, obj

        # CLI: --timeout via flag -> TIMEOUT, exit 1
        p = run_cli("--timeout", "1", str(slow))
        assert p.returncode == 1 and "TIMEOUT" in p.stdout, (p.returncode, p.stdout, p.stderr)

        # CLI: --all under a temp tools root (only fast fixtures there)
        tools_root = root / "tools"
        write(tools_root / "alpha", PASSING)
        write(tools_root / "beta", PASSING)
        (tools_root / "gamma").mkdir(parents=True)  # no self_test.py: skipped
        p = run_cli("--all", "--tools-dir", str(tools_root))
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "passed=2 failed=0 total=2" in p.stdout, p.stdout

        # CLI: usage errors -> exit 2
        for args in [(), ("--timeout", "0", str(good)), ("--timeout", "-1", str(good)),
                     ("--all", "--tools-dir", str(root / "missing-tools"))]:
            p = run_cli(*args)
            assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)

    print("PASS")


if __name__ == "__main__":
    main()
