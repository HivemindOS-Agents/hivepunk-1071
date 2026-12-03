#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_check as c

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def py(code):
    return [sys.executable, "-c", code]


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ok_cmd = py("print('restored-ok')")
        r = c.run_check(ok_cmd, attempts=3, timeout=5)
        check(r["restored"] is True and r["attempts_used"] == 1 and r["attempts"][0]["status"] == "ok" and "restored-ok" in r["attempts"][0]["stdout"], "immediate success restores on attempt 1")
        check(r["attempts"][0]["returncode"] == 0 and r["attempts"][0]["duration_ms"] is not None, "success attempt records returncode and duration")
        counter = td / "counter.txt"
        flaky = py("import pathlib,sys; p=pathlib.Path(sys.argv[1]); n=int(p.read_text()) if p.exists() else 0; p.write_text(str(n+1)); print('try',n+1); sys.exit(0 if n>=1 else 7)")
        flaky = flaky + [str(counter)]
        r = c.run_check(flaky, attempts=3, timeout=5)
        check(r["restored"] is True and r["attempts_used"] == 2, "fail-then-success restores on attempt 2")
        check([a["status"] for a in r["attempts"]] == ["failed", "ok"] and r["attempts"][0]["returncode"] == 7, "first attempt failure is logged before success")
        check(counter.read_text() == "2", "flaky fixture ran exactly twice")
        r = c.run_check(py("import sys; sys.exit(3)"), attempts=2, timeout=5)
        check(r["restored"] is False and r["attempts_used"] == 2 and [a["returncode"] for a in r["attempts"]] == [3, 3], "always-fail uses all attempts and is not restored")
        r = c.run_check(py("import time; time.sleep(5)"), attempts=2, timeout=0.2)
        check(r["restored"] is False and [a["status"] for a in r["attempts"]] == ["timeout", "timeout"], "slow command times out on each attempt")
        check(all(a["returncode"] is None for a in r["attempts"]), "timeout attempts have no returncode")
        missing = [str(td / "no-such-cmd-xyz")]
        r = c.run_check(missing, attempts=2, timeout=5)
        check(r["restored"] is False and [a["status"] for a in r["attempts"]] == ["error", "error"] and r["attempts"][0]["stderr"], "missing command is an error attempt, not a crash")
        log = td / "attempts.log"
        r = c.run_check(py("import sys; sys.exit(1)"), attempts=2, timeout=5, log_path=str(log))
        lines = log.read_text(encoding="utf-8").splitlines()
        check(len(lines) == 2 and [json.loads(x)["attempt"] for x in lines] == [1, 2], "log file records one JSON line per attempt")
        check(r["restored"] is False, "logged run is not restored")
        text = c.format_result(r)
        check("attempt 1/2: failed" in text and "restored: no" in text, "format_result prints attempts and restored flag")
        rc, out = cli(["--", "python3", "-c", "print(1)"] if shutil_ok() else ["--"] + ok_cmd)
        check(rc == 0 and "restored: yes" in out, "CLI exits 0 when restored")
        rc, out = cli(["--json", "--"] + py("import sys; sys.exit(4)"))
        data = json.loads(out)
        check(rc == 1 and data["restored"] is False and data["attempts"][0]["returncode"] == 4, "CLI --json exits 1 when not restored")
        rc, out = cli(["--json", "--"] + ok_cmd)
        check(rc == 0 and json.loads(out)["restored"] is True, "CLI --json exits 0 when restored")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 with no arguments")
        rc, out = cli(["--",])
        check(rc == 2, "CLI exits 2 with -- and no command")
        rc, out = cli(ok_cmd)
        check(rc == 2, "CLI exits 2 when command is given without --")
        rc, out = cli(["--bogus", "--"] + ok_cmd)
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli(["--attempts", "0", "--"] + ok_cmd)
        check(rc == 2, "CLI exits 2 on attempts=0")
        rc, out = cli(["--attempts", "99", "--"] + ok_cmd)
        check(rc == 2, "CLI exits 2 on attempts above the bound")
        rc, out = cli(["--timeout", "0", "--"] + ok_cmd)
        check(rc == 2, "CLI exits 2 on zero timeout")
        rc, out = cli(["--json", "--json", "--"] + ok_cmd)
        check(rc == 2, "CLI exits 2 on duplicated --json")
        for bad, label in ((lambda: c.run_check([], attempts=1), "empty command"), (lambda: c.run_check(ok_cmd, attempts=0), "attempts=0"), (lambda: c.run_check(ok_cmd, timeout=99), "timeout too large"), (lambda: c.run_check(ok_cmd, delay=-1), "negative delay")):
            try:
                bad()
                check(False, "run_check raises ValueError for %s" % label)
            except ValueError:
                check(True, "run_check raises ValueError for %s" % label)
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


def shutil_ok():
    return True


if __name__ == "__main__":
    sys.exit(main())
