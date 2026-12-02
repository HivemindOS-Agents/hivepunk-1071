#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp files only."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_retry as c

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


def fake_runner(results):
    calls = {"n": 0}
    def run(command, timeout):
        i = min(calls["n"], len(results) - 1)
        calls["n"] += 1
        return dict(results[i])
    run.calls = calls
    return run


OK = {"returncode": 0, "stdout": "restored\n", "stderr": "", "timed_out": False, "duration_sec": 0.01}
BAD = {"returncode": 1, "stdout": "", "stderr": "stalled", "timed_out": False, "duration_sec": 0.02}
SLOW = {"returncode": None, "stdout": "", "stderr": "", "timed_out": True, "duration_sec": 5.0}


def main():
    check(c.is_completed(OK), "exit 0 is completed")
    check(not c.is_completed(BAD), "non-zero exit is not completed")
    check(not c.is_completed(SLOW), "timeout is not completed")
    check(not c.is_completed(OK, "invisible"), "missing expect-output is not completed")
    check(c.is_completed(OK, "restored"), "expect-output present is completed")
    sleeps = []
    r = fake_runner([BAD, OK])
    s = c.run_with_retries(["restore"], max_attempts=3, delay=0.5, runner=r, sleep=lambda d: sleeps.append(d))
    check(s["completed"] and s["attempts_made"] == 2, "retry then success stops early")
    check(sleeps == [0.5], "sleeps once between attempts")
    check([a["completed"] for a in s["attempts"]] == [False, True], "per-attempt completion flags")
    r = fake_runner([SLOW])
    s = c.run_with_retries(["restore"], max_attempts=2, delay=0, runner=r, sleep=lambda d: None)
    check(not s["completed"] and s["attempts_made"] == 2 and all(a["timed_out"] for a in s["attempts"]), "bounded retries on timeout")
    check(c.run_with_retries(["x"], max_attempts=1, runner=fake_runner([OK]), sleep=lambda d: None)["attempts_made"] == 1, "max_attempts=1 runs once")
    for bad in ([], "restore", [""], None):
        try:
            c.run_with_retries(bad, runner=fake_runner([OK]))
            raised = False
        except ValueError:
            raised = True
        check(raised, "rejects bad argv %r" % (bad,))
    try:
        c.run_with_retries(["x"], max_attempts=0, runner=fake_runner([OK]))
        raised = False
    except ValueError:
        raised = True
    check(raised, "rejects max_attempts=0")
    with tempfile.TemporaryDirectory() as td:
        log = Path(td) / "log.jsonl"
        s = c.run_with_retries(["restore"], runner=fake_runner([BAD, OK]), sleep=lambda d: None)
        c.write_log(s, log)
        lines = [json.loads(x) for x in log.read_text().splitlines()]
        check(len(lines) == 3 and lines[0]["attempt"] == 1 and lines[-1].get("summary") is True, "jsonl log has attempts + summary")
        check(lines[-1]["completed"] is True, "log summary says restore completed")
        txt = c.format_summary(s)
        check("restore_completed: True" in txt, "text summary reports completion")
        rc = c.main(["--max-attempts", "1", "--delay", "0", "--log", str(log), "--", sys.executable, "-c", "import sys; sys.exit(0)"])
        check(rc == 0, "CLI exits 0 when real command succeeds")
        rc = c.main(["--max-attempts", "2", "--delay", "0", "--", sys.executable, "-c", "import sys; sys.exit(3)"])
        check(rc == 1, "CLI exits 1 when real command fails")
    check(c.main([]) == 2, "CLI exits 2 without command")
    check(c.main(["--max-attempts", "0", "--", "x"]) == 2, "CLI exits 2 on bad max-attempts")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
