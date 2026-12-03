#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import itertools
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_wrap as c

CHECKS = 0
PASSED = 0
_FIXTURE_N = itertools.count(1)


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


def flaky_script(td, succeed_on):
    """Restore stand-in that fails until attempt count reaches succeed_on.

    Each fixture gets its own unique counter file: sharing one
    counter across fixtures in the same temp dir would let an
    earlier fixture's count leak into a later one and make it
    succeed earlier than its succeed_on threshold.
    """
    counter = td / ("count_%d.txt" % next(_FIXTURE_N))
    script = td / ("restore_%d.py" % next(_FIXTURE_N))
    script.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "p = Path(%r)\n"
        "n = int(p.read_text()) if p.exists() else 0\n"
        "n += 1\n"
        "p.write_text(str(n))\n"
        "sys.exit(0 if n >= %d else 1)\n" % (str(counter), succeed_on),
        encoding="utf-8")
    return [sys.executable, str(script)]


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        log = td / "restore.log"
        cmd = flaky_script(td, 1)
        r = c.run_restore(cmd, attempts=3, backoff=0, log_path=str(log))
        check(r["ok"] is True and r["exit_code"] == 0 and r["attempts_made"] == 1, "succeeds on first attempt")
        text = log.read_text(encoding="utf-8")
        check("attempt 1/3: exit=0" in text and "outcome=success" in text, "log records first-attempt success")
        check("T" in text.splitlines()[0], "log lines are timestamped")
        log2 = td / "restore2.log"
        cmd = flaky_script(td, 3)
        r = c.run_restore(cmd, attempts=3, backoff=0, log_path=str(log2))
        check(r["ok"] is True and r["attempts_made"] == 3, "succeeds after two retries")
        text = log2.read_text(encoding="utf-8")
        check(text.count("outcome=failed") == 2 and "retry in 0s" in text, "log records failed attempts and retry delays")
        log3 = td / "restore3.log"
        cmd = flaky_script(td, 99)
        r = c.run_restore(cmd, attempts=2, backoff=0, log_path=str(log3))
        check(r["ok"] is False and r["exit_code"] == 1 and r["attempts_made"] == 2, "exhausted retries return exit 1 shape")
        check(r["last_attempt_exit"] == 1, "exhausted result keeps last attempt exit")
        check("exhausted" in log3.read_text(encoding="utf-8"), "log records exhaustion")
        delays = []
        codes = iter([1, 1, 0])
        r = c.run_restore(["restore"], attempts=3, backoff=0.5, log_path=None,
                          runner=lambda cmd, timeout=None: next(codes),
                          sleeper=delays.append)
        check(r["ok"] is True and delays == [0.5, 1.0], "backoff doubles between attempts and stops on success")
        r = c.run_restore(["no-such-exe-xyz"], attempts=2, backoff=0, log_path=str(td / "missing.log"))
        check(r["ok"] is False and r["last_attempt_exit"] == 127, "missing executable counts as failed attempt (127)")
        for kwargs, label in [
            (dict(command=[]), "empty command raises ValueError"),
            (dict(command=["x"], attempts=0), "attempts=0 raises ValueError"),
            (dict(command=["x"], attempts=1.5), "non-int attempts raises ValueError"),
            (dict(command=["x"], backoff=-1), "negative backoff raises ValueError"),
            (dict(command=["x"], timeout=0), "timeout=0 raises ValueError"),
            (dict(command=[1]), "non-string command raises ValueError"),
        ]:
            try:
                c.run_restore(**kwargs)
                check(False, label)
            except ValueError:
                check(True, label)
        check("ok:" in c.format_result({"ok": True, "attempts_made": 2}), "format_result success line")
        check("error:" in c.format_result({"ok": False, "attempts_made": 2, "last_attempt_exit": 1}), "format_result exhausted line")
        cmd = flaky_script(td, 2)
        rc, out = cli(["--attempts", "3", "--backoff", "0", "--log", str(td / "cli.log"), "--"] + cmd)
        check(rc == 0 and "ok:" in out, "CLI exits 0 when restore eventually succeeds")
        cmd = flaky_script(td, 99)
        rc, out = cli(["--attempts", "2", "--backoff", "0", "--log", str(td / "cli2.log"), "--"] + cmd)
        check(rc == 1 and "error:" in out, "CLI exits 1 when retries exhausted")
        rc, out = cli(["--attempts", "2"])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without -- separator")
        rc, out = cli([])
        check(rc == 2, "CLI exits 2 with no args")
        rc, out = cli(["--attempts", "0", "--", "x"])
        check(rc == 2, "CLI exits 2 on attempts=0")
        rc, out = cli(["--attempts", "abc", "--", "x"])
        check(rc == 2, "CLI exits 2 on non-numeric attempts")
        rc, out = cli(["--bogus", "--", "x"])
        check(rc == 2, "CLI exits 2 on unknown option")
        rc, out = cli(["--attempts"])
        check(rc == 2, "CLI exits 2 on --attempts without value")
        rc, out = cli(["--", "--attempts"])
        check(rc == 1, "CLI treats args after -- as the command, not options")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
