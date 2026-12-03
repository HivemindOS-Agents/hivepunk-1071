#!/usr/bin/env python3
"""Wrap a caller-supplied command with bounded retries and a log.

Stdlib only. Each attempt runs the command with a per-try
timeout. A log file records every attempt and whether the
restore completed (exit code 0). Exit: 0 completed, 1 not
completed after all attempts, 2 usage error.
"""
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def _now():
    return datetime.now(timezone.utc).isoformat()


def _validate(command, retries, timeout):
    if not command or not all(isinstance(x, str) and x for x in command):
        raise ValueError("command must be a non-empty list of non-empty strings")
    if not isinstance(retries, int) or retries < 1:
        raise ValueError("retries must be an integer >= 1 (total attempts)")
    if timeout is not None and (not isinstance(timeout, (int, float)) or timeout <= 0):
        raise ValueError("timeout must be a positive number of seconds or None")


def _append_log(log_path, lines):
    if log_path is None:
        return
    path = Path(log_path)
    if path.parent and str(path.parent) not in ("", "."):
        path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for line in lines:
            fh.write(line + "\n")


def run_restore(command, retries=3, timeout=10.0, log_path=None):
    """Run command up to `retries` times. Returns a result dict.

Result: {command, attempts: [...], restore_completed: bool,
         attempts_used: int}. Each attempt records attempt number,
         exit_code (None on timeout/OSError), timed_out, error and
         started_at. Never raises for a failed/timed-out attempt;
         raises ValueError only for invalid arguments.
    """
    _validate(command, retries, timeout)
    attempts = []
    lines = []
    completed = False
    for n in range(1, retries + 1):
        rec = {"attempt": n, "started_at": _now(), "exit_code": None,
               "timed_out": False, "error": None}
        try:
            proc = subprocess.run(list(command), timeout=timeout,
                                  capture_output=True, text=True)
            rec["exit_code"] = proc.returncode
            rec["stdout_tail"] = proc.stdout[-500:]
            rec["stderr_tail"] = proc.stderr[-500:]
        except subprocess.TimeoutExpired as exc:
            rec["timed_out"] = True
            rec["error"] = "TimeoutExpired after %s s" % timeout
            rec["stdout_tail"] = (exc.stdout or "")[-500:] if isinstance(exc.stdout, str) else ""
            rec["stderr_tail"] = (exc.stderr or "")[-500:] if isinstance(exc.stderr, str) else ""
        except OSError as exc:
            rec["error"] = "%s: %s" % (type(exc).__name__, exc)
        attempts.append(rec)
        ok = rec["exit_code"] == 0
        lines.append("attempt=%d started_at=%s exit_code=%s timed_out=%s error=%s"
                     % (n, rec["started_at"], rec["exit_code"], rec["timed_out"], rec["error"]))
        if ok:
            completed = True
            lines.append("restore_completed=True attempts_used=%d" % n)
            break
    if not completed:
        lines.append("restore_completed=False attempts_used=%d" % len(attempts))
    _append_log(log_path, lines)
    return {"command": list(command), "attempts": attempts,
            "attempts_used": len(attempts), "restore_completed": completed}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    log_path, retries, timeout, command = None, 3, 10.0, []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            command = args[i + 1:]
            break
        if a in ("--log", "--retries", "--timeout") and i + 1 < len(args):
            try:
                if a == "--log":
                    log_path = args[i + 1]
                elif a == "--retries":
                    retries = int(args[i + 1])
                else:
                    timeout = float(args[i + 1])
            except ValueError:
                print("error: invalid value for %s" % a)
                return 2
            i += 2
        else:
            print("usage: python3 cursor_restore_wrap.py [--log LOG] [--retries N] [--timeout SECONDS] -- COMMAND [ARGS...]")
            return 2
    if not command:
        print("usage: python3 cursor_restore_wrap.py [--log LOG] [--retries N] [--timeout SECONDS] -- COMMAND [ARGS...]")
        return 2
    try:
        result = run_restore(command, retries=retries, timeout=timeout, log_path=log_path)
    except ValueError as exc:
        print("error: %s" % exc)
        return 2
    print("attempts_used: %d" % result["attempts_used"])
    print("restore_completed: %s" % result["restore_completed"])
    if log_path:
        print("log: %s" % log_path)
    return 0 if result["restore_completed"] else 1


if __name__ == "__main__":
    sys.exit(main())
