#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp files only.
Uses the current Python interpreter as the fake command only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_wrap as w

CHECKS = 0
PASSED = 0
PY = sys.executable


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def run_cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = w.main(args)
    return rc, buf.getvalue()


def fake(path, body):
    path.write_text(body, encoding="utf-8")
    return [PY, str(path)]


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # Success on retry: first attempt exits 1, second exits 0.
        counter = td / "count.txt"
        flaky = td / "flaky.py"
        cmd = fake(flaky, "import sys\nc='" + str(counter) + "'\ntry:\n n=int(open(c).read())\nexcept Exception:\n n=0\nopen(c,'w').write(str(n+1))\nsys.exit(0 if n>=1 else 1)\n")
        log = td / "restore.log"
        r = w.run_restore(cmd, retries=3, timeout=10, log_path=str(log))
        check(r["restore_completed"] is True, "success-on-retry: restore_completed True")
        check(r["attempts_used"] == 2, "success-on-retry: 2 attempts used")
        check(r["attempts"][0]["exit_code"] == 1 and r["attempts"][1]["exit_code"] == 0, "success-on-retry: exit codes 1 then 0")
        text = log.read_text(encoding="utf-8")
        check("attempt=1" in text and "attempt=2" in text, "log records each attempt")
        check("restore_completed=True" in text, "log records restore completed")
        # Persistent failure uses all bounded attempts.
        checker = td / "fail.py"
        cmd = fake(checker, "import sys; sys.exit(1)\n")
        log2 = td / "fail.log"
        r = w.run_restore(cmd, retries=3, timeout=10, log_path=str(log2))
        check(r["restore_completed"] is False and r["attempts_used"] == 3, "failure: 3 bounded attempts, not completed")
        check("restore_completed=False" in log2.read_text(encoding="utf-8"), "failure: log records not completed")
        # Timeout per try.
        sleeper = td / "sleep.py"
        cmd = fake(sleeper, "import time; time.sleep(5)\n")
        log3 = td / "timeout.log"
        r = w.run_restore(cmd, retries=2, timeout=0.5, log_path=str(log3))
        check(r["restore_completed"] is False and r["attempts_used"] == 2, "timeout: 2 attempts, not completed")
        check(all(a["timed_out"] for a in r["attempts"]), "timeout: every attempt timed_out")
        check("timed_out=True" in log3.read_text(encoding="utf-8"), "timeout: log records timed_out")
        # Immediate success uses one attempt.
        okf = td / "ok.py"
        cmd = fake(okf, "import sys; sys.exit(0)\n")
        r = w.run_restore(cmd, retries=3, timeout=10)
        check(r["restore_completed"] is True and r["attempts_used"] == 1, "immediate success: 1 attempt")
        # Missing executable is a recorded failed attempt, not a crash.
        r = w.run_restore([str(td / "no-such-exe")], retries=2, timeout=5)
        check(r["restore_completed"] is False and r["attempts"][0]["error"], "missing executable: recorded error, no crash")
        # Invalid arguments raise ValueError.
        for bad in (([], 3, 10), ([PY], 0, 10), ([PY], 3, 0)):
            try:
                w.run_restore(bad[0], retries=bad[1], timeout=bad[2])
                check(False, "invalid args rejected")
            except ValueError:
                check(True, "invalid args rejected")
        # CLI: success, failure, usage.
        log4 = td / "cli.log"
        rc, out = run_cli(["--log", str(log4), "--retries", "3", "--timeout", "10", "--", PY, str(okf)])
        check(rc == 0 and "restore_completed: True" in out, "CLI success exits 0")
        check(log4.is_file(), "CLI writes log file")
        rc, out = run_cli(["--retries", "2", "--", PY, str(checker)])
        check(rc == 1 and "restore_completed: False" in out, "CLI failure exits 1")
        rc, out = run_cli(["--", PY, str(sleeper), ])
        check(rc in (0, 1), "CLI sleeper without short timeout handled (may run)")
        rc, out = run_cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without command")
        rc, out = run_cli(["--retries", "0", "--", PY, str(okf)])
        check(rc == 2, "CLI exits 2 on retries=0")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
