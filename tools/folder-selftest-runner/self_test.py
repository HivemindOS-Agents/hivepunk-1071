#!/usr/bin/env python3
"""Folder-alone self-test for folder_selftest_runner.py (temp fixtures only).

Builds fake tool folders in a temp directory (one passing, one
failing, one slow, one with no self_test.py), invokes this
folder's runner via subprocess, and checks CSV/JSON output,
ordered rows, per-folder statuses, cwd isolation, timeouts,
and exit codes 0/1/2."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from folder_selftest_runner import run_many, run_one, render_csv  # noqa: E402

SCRIPT = HERE / "folder_selftest_runner.py"

PASSING = "import pathlib; pathlib.Path('cwd_marker.txt').write_text('ran-here'); print('PASS')\n"
FAILING = "import sys; print('boom-marker'); sys.exit(3)\n"
SLOW = "import time; time.sleep(10); print('never')\n"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=120)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def make_tool(base, name, body):
    d = Path(base) / name
    d.mkdir(parents=True, exist_ok=True)
    if body is not None:
        (d / "self_test.py").write_text(body)
    return d


def main():
    with tempfile.TemporaryDirectory() as td:
        good = make_tool(td, "good-tool", PASSING)
        bad = make_tool(td, "bad-tool", FAILING)
        slow = make_tool(td, "slow-tool", SLOW)
        empty = make_tool(td, "empty-tool", None)
        ghost = Path(td) / "ghost-tool"

        # Importable API: run_one on passing fixture also proves
        # cwd=that folder (the fake writes its marker there).
        row = run_one(good)
        assert row["status"] == "pass" and row["returncode"] == 0 and row["detail"] == "PASS", row
        assert row["folder"] == str(good) and isinstance(row["seconds"], float), row
        assert (good / "cwd_marker.txt").read_text() == "ran-here"
        assert not (HERE / "cwd_marker.txt").exists(), "marker leaked into runner folder"
        row = run_one(bad)
        assert row["status"] == "fail" and row["returncode"] == 3 and row["detail"] == "boom-marker", row
        row = run_one(empty)
        assert row["status"] == "missing" and row["returncode"] is None and "no self_test.py" in row["detail"], row
        row = run_one(ghost)
        assert row["status"] == "missing" and row["returncode"] is None and "not found" in row["detail"], row
        row = run_one(slow, timeout=1)
        assert row["status"] == "timeout" and row["returncode"] is None, row
        assert 1.0 <= row["seconds"] < 10, row

        # run_many: order preserved, summary/clean counted over all statuses.
        res = run_many([good, bad, empty, ghost], timeout=10)
        assert [r["status"] for r in res["rows"]] == ["pass", "fail", "missing", "missing"], res
        assert res["summary"] == {"total": 4, "pass": 1, "fail": 3} and res["clean"] is False, res
        res = run_many([good], timeout=10)
        assert res["summary"] == {"total": 1, "pass": 1, "fail": 0} and res["clean"] is True, res
        parsed = rows_of(render_csv(res))
        assert parsed[0] == ["folder", "status", "returncode", "seconds", "detail"], parsed
        assert parsed[1][0] == str(good) and parsed[1][1:3] == ["pass", "0"] and parsed[1][4] == "PASS", parsed
        float(parsed[1][3])  # seconds column is numeric text

        # CLI, text CSV: all-pass exits 0.
        p = cli(good); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[0] == ["folder", "status", "returncode", "seconds", "detail"] and len(out) == 2, out
        assert out[1][1:3] == ["pass", "0"] and out[1][4] == "PASS", out
        # CLI: any failing/missing/timeout folder exits 1, order kept.
        p = cli(good, bad, empty, ghost)
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert [r[1] for r in out[1:]] == ["pass", "fail", "missing", "missing"], out
        assert out[2][2] == "3" and out[2][4] == "boom-marker", out
        assert out[3][2] == "" and out[4][2] == "", out
        # CLI --json: same rows in structured form.
        p = cli("--json", good, bad)
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert [r["status"] for r in obj["rows"]] == ["pass", "fail"], obj
        assert obj["rows"][0]["returncode"] == 0 and obj["rows"][1]["returncode"] == 3, obj
        assert obj["summary"] == {"total": 2, "pass": 1, "fail": 1} and obj["clean"] is False, obj
        assert all(set(r.keys()) == {"folder", "status", "returncode", "seconds", "detail"} for r in obj["rows"]), obj
        p = cli("--json", good); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        # CLI timeout flag: slow fixture is killed and reported, exit 1.
        p = cli("--timeout", "1", "--json", slow)
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][0]["status"] == "timeout" and obj["rows"][0]["returncode"] is None, obj
        assert obj["summary"] == {"total": 1, "pass": 0, "fail": 1}, obj
        # CSV quoting: a detail containing a comma round-trips.
        comma = make_tool(td, "comma-tool", "print('a,b')\nimport sys; sys.exit(2)\n")
        p = cli(comma); assert p.returncode == 1, (p.returncode, p.stdout)
        out = rows_of(p.stdout)
        assert out[1][1] == "fail" and out[1][4] == "a,b", out
        # Usage errors exit 2 and emit no report rows on stdout.
        for args in [(), ("--json",), ("--timeout", "0", good), ("--timeout", "-1", good),
                     ("--timeout", "bogus", good), ("--nope", good), ("--timeout",)]:
            p = cli(*args)
            assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
            assert "folder,status,returncode" not in p.stdout, (args, p.stdout)
        # Help exits 0.
        p = cli("--help"); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
