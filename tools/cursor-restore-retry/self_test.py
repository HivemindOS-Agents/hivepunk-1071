#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp files only.

Fixtures are throwaway scripts in a temp dir; no real
cursor-restore or other system command is ever run.
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_guard as g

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


def raises_plan_error(raw):
    try:
        g.validate_plan(raw)
    except g.PlanError:
        return True
    return False


SUCCEED = "import sys\nsys.exit(0)\n"
ALWAYS_FAIL = "import sys\nsys.exit(3)\n"
FLAKY = (
    "import sys\n"
    "p = sys.argv[1]\n"
    "try:\n"
    "    n = int(open(p).read().strip() or '0')\n"
    "except FileNotFoundError:\n"
    "    n = 0\n"
    "n += 1\n"
    "open(p, 'w').write(str(n))\n"
    "sys.exit(0 if n >= 3 else 1)\n"
)
SLOW = "import time\ntime.sleep(5)\n"


def fixture(td, name, source):
    path = Path(td) / name
    path.write_text(source)
    return str(path)


def read_log(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def main():
    # Validation bounds.
    good = g.validate_plan({"command": ["x", "y"]})
    check(good["max_attempts"] == 3 and good["timeout_s"] == 10.0, "defaults applied")
    check(raises_plan_error({"command": "cursor-restore"}), "shell-string command rejected")
    check(raises_plan_error({"command": []}), "empty command rejected")
    check(raises_plan_error({"command": ["x"], "max_attempts": 0}), "max_attempts 0 rejected")
    check(raises_plan_error({"command": ["x"], "max_attempts": 11}), "max_attempts >10 rejected")
    check(raises_plan_error({"command": ["x"], "timeout_s": 0}), "timeout 0 rejected")
    check(raises_plan_error({"command": ["x"], "timeout_s": 61}), "timeout >60 rejected")
    check(raises_plan_error({"command": ["x"], "retry_delay_s": -1}), "negative delay rejected")
    check(raises_plan_error({"command": ["x"], "success_exit_codes": []}), "empty success codes rejected")
    check(not raises_plan_error({"command": ["x"], "max_attempts": 10, "timeout_s": 60}), "boundary values accepted")
    with tempfile.TemporaryDirectory() as td:
        succeed = fixture(td, "succeed.py", SUCCEED)
        fail = fixture(td, "fail.py", ALWAYS_FAIL)
        flaky = fixture(td, "flaky.py", FLAKY)
        slow = fixture(td, "slow.py", SLOW)
        log = Path(td) / "log.jsonl"
        counter = Path(td) / "counter.txt"
        # Dry-run executes nothing.
        res = g.run_plan({"command": [sys.executable, flaky, str(counter)],
                          "max_attempts": 3, "retry_delay_s": 0},
                         log_path=str(log), dry_run=True)
        check(res["status"] == "planned" and not counter.exists(), "dry-run validates without executing")
        # Immediate success: one attempt.
        log.write_text("")
        res = g.run_plan({"command": [sys.executable, succeed], "retry_delay_s": 0},
                         log_path=str(log))
        rows = read_log(log)
        check(res["status"] == "completed" and len(res["attempts"]) == 1, "success on first attempt")
        check(rows[-1]["event"] == "completed" and rows[-1]["attempts"] == 1, "completion log final line completed")
        check(all(r.get("event") == "attempt" for r in rows[:-1]), "log has attempt lines before final line")
        # Flaky: fails twice, succeeds on attempt 3.
        log.write_text("")
        res = g.run_plan({"command": [sys.executable, flaky, str(counter)],
                          "max_attempts": 5, "retry_delay_s": 0},
                         log_path=str(log))
        check(res["status"] == "completed" and len(res["attempts"]) == 3, "flaky fixture completes on attempt 3")
        check(counter.read_text() == "3", "flaky counter incremented once per attempt")
        # Always failing: bounded, never exceeds max_attempts.
        log.write_text("")
        res = g.run_plan({"command": [sys.executable, fail],
                          "max_attempts": 2, "retry_delay_s": 0},
                         log_path=str(log))
        rows = read_log(log)
        check(res["status"] == "failed" and len(res["attempts"]) == 2, "always-fail stops at max_attempts")
        check(res["final_exit_code"] == 3 and rows[-1]["event"] == "failed", "failure recorded with exit code")
        # Timeout counts as an attempt and is bounded.
        res = g.run_plan({"command": [sys.executable, slow],
                          "max_attempts": 2, "timeout_s": 0.2, "retry_delay_s": 0})
        check(res["status"] == "failed" and len(res["attempts"]) == 2
              and all(a["timed_out"] for a in res["attempts"]), "timeout attempts bounded")
        # Missing executable: failed attempt, no crash.
        res = g.run_plan({"command": [str(Path(td) / "no-such-binary")],
                          "max_attempts": 1, "retry_delay_s": 0})
        check(res["status"] == "failed" and res["final_exit_code"] is None, "missing executable -> failed, no crash")
        # CLI exit codes.
        plan_ok = Path(td) / "ok.json"
        plan_ok.write_text(json.dumps({"command": [sys.executable, succeed], "retry_delay_s": 0}))
        check(g.main([str(plan_ok), "--log", str(log)]) == 0, "CLI exits 0 on completed")
        plan_bad = Path(td) / "bad.json"
        plan_bad.write_text(json.dumps({"command": [sys.executable, fail], "max_attempts": 1, "retry_delay_s": 0}))
        check(g.main([str(plan_bad)]) == 1, "CLI exits 1 on failed")
        plan_invalid = Path(td) / "invalid.json"
        plan_invalid.write_text("not json")
        check(g.main([str(plan_invalid)]) == 2, "CLI exits 2 on invalid plan")
        plan_shell = Path(td) / "shell.json"
        plan_shell.write_text(json.dumps({"command": "echo hi"}))
        check(g.main([str(plan_shell)]) == 2, "CLI exits 2 on shell-string plan")
        missing_plan = Path(td) / "nope.json"
        check(g.main([str(missing_plan)]) == 2, "CLI exits 2 on unreadable plan")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = g.main([str(plan_ok), "--dry-run", "--log", str(log)])
        out = json.loads(buf.getvalue())
        check(rc == 0 and out["status"] == "planned", "CLI --dry-run prints planned JSON, exit 0")
        rows = read_log(log)
        check(rows[-1]["event"] == "planned", "dry-run logged as planned")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
