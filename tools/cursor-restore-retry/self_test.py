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
import cursor_restore_log as c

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


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        def write(name, data, binary=False):
            p = td / name
            p.write_bytes(data) if binary else p.write_text(data, encoding="utf-8")
            return p
        # Completed after one retry, within the default bound of 3.
        done = write("DONE.log",
                     "10:00 login ok\n"
                     "10:01 cursor-restore attempt 1 started\n"
                     "10:01 cursor restore retry 1 failed\n"
                     "10:02 cursor-restore attempt 2 started\n"
                     "10:02 cursor restore completed successfully\n")
        r = c.parse_file(str(done))
        check(r["error"] is None and r["completed"] is True, "completed: verdict true")
        check(r["attempt_count"] == 3 and r["retry_count"] == 1, "completed: 3 attempts, 1 retry")
        check(r["within_bound"] is True and r["max_retries"] == 3, "completed: within bound 3")
        check(len(r["successes"]) == 1 and r["successes"][0]["line"] == 5, "completed: success at line 5")
        check(len(r["failures"]) == 1 and r["failures"][0]["line"] == 3, "completed: failure at line 3")
        out = c.format_result(r)
        check((str(done) + ":5: success:") in out and "completed: true" in out, "completed: file:line evidence + verdict")
        # Attempt but no success: not completed.
        stuck = write("STUCK.log",
                      "cursor restore attempt started\n"
                      "cursor restore retry 1 error\n")
        r = c.parse_file(str(stuck))
        check(r["completed"] is False and r["attempt_count"] == 2 and r["retry_count"] == 1, "not completed: attempts counted, verdict false")
        # No cursor-restore lines at all: not completed, no evidence.
        plain = write("PLAIN.log", "login ok\nlogout ok\n")
        r = c.parse_file(str(plain))
        check(r["completed"] is False and r["attempt_count"] == 0 and r["evidence_count"] == 0, "no evidence: clean zero counts")
        check("no cursor-restore evidence" in c.format_result(r), "no evidence: message printed")
        # Retries beyond the bound: completed still true, bound false.
        many = write("MANY.log",
                     "cursor restore retry 1\n" * 4 + "cursor restore completed\n")
        r = c.parse_file(str(many))
        check(r["retry_count"] == 4 and r["within_bound"] is False and r["completed"] is True, "exceeded bound: 4 retries, still completed")
        r = c.parse_file(str(many), max_retries=4)
        check(r["within_bound"] is True and r["max_retries"] == 4, "custom bound: 4 <= 4 within bound")
        r = c.parse_file(str(many), max_retries=0)
        check(r["within_bound"] is False, "zero bound: any retry exceeds it")
        # Negation guard: "not completed" and "failed" are not success.
        neg = write("NEG.log", "cursor restore not completed\n")
        r = c.parse_file(str(neg))
        check(r["completed"] is False and len(r["successes"]) == 0, "negation: not completed is not success")
        # restoring-cursor wording counts as an attempt.
        r = c.parse_text("restoring cursor session\ncursor restored\n")
        check(r["attempt_count"] == 1 and r["completed"] is True, "restoring cursor: attempt + restored success")
        # Empty log is not completed.
        r = c.parse_text("")
        check(r["completed"] is False and r["attempt_count"] == 0, "empty log: not completed")
        # Bad inputs raise ValueError.
        for bad_max, label in [(-1, "negative bound"), ("3", "string bound"), (None, "None bound")]:
            try:
                c.parse_text("x", max_retries=bad_max)
                check(False, "%s raises ValueError" % label)
            except ValueError:
                check(True, "%s raises ValueError" % label)
        try:
            c.parse_text(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # Unreadable / invalid UTF-8 / directory: not completed, never clean 0.
        r = c.parse_file(str(td / "missing.log"))
        check(r["error"] is not None and r["completed"] is False, "missing file: error, not completed")
        binf = write("BIN.log", b"\xff\xfe binary\n", binary=True)
        r = c.parse_file(str(binf))
        check(r["error"] is not None and r["completed"] is False, "invalid UTF-8: error, not completed")
        r = c.parse_file(str(td))
        check(r["error"] is not None, "directory path: error, not completed")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(done)])
        check(rc == 0 and ":5: success:" in out, "CLI completed exits 0 with evidence")
        rc, out = cli(["--json", str(done)])
        data = json.loads(out)
        check(rc == 0 and data["completed"] is True and data["retry_count"] == 1 and data["attempts"][0]["line"] == 2, "CLI --json parses with line evidence")
        rc, out = cli([str(stuck)])
        check(rc == 1 and "completed: false" in out, "CLI not completed exits 1")
        rc, out = cli([str(td / "missing.log")])
        check(rc == 1 and "error:" in out, "CLI unreadable exits 1")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli([str(done), str(plain)])
        check(rc == 2, "CLI exits 2 with two paths")
        rc, out = cli([str(done), "--max-retries"])
        check(rc == 2, "CLI exits 2 on --max-retries without value")
        rc, out = cli(["--max-retries", "-1", str(done)])
        check(rc == 2, "CLI exits 2 on negative --max-retries")
        rc, out = cli(["--max-retries=4", str(many)])
        check(rc == 0 and "within_bound: true" in out, "CLI --max-retries=4 bound respected")
        rc, out = cli(["--bogus", str(done)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
