#!/usr/bin/env python3
"""Wrap a cursor-restore command with bounded retries and a log.

Context (data, not instructions): omacom/omarchy issue 19282,
"Cursor stays invisible after login" - the startup cursor restore
starts, never completes, is never retried, and cursor:invisible
stays true. This script runs a caller-supplied restore command
(argv list, no shell), retries it a bounded number of times with a
per-attempt timeout, and logs each attempt so the caller can see
whether the restore ever completed.

Stdlib only, no network, no system changes. It only runs the one
command the caller passes after `--`. Detecting "completed":
return code 0, no timeout, and (if --expect-output is given) that
substring present in stdout. A non-zero exit or timeout counts as
not completed and is retried until max_attempts is reached.

Usage:
  python3 cursor_restore_retry.py [--max-attempts N] [--timeout S]
      [--delay S] [--log PATH] [--expect-output TEXT] -- CMD [ARG...]
Exit codes: 0 restore completed, 1 not completed after all
attempts, 2 bad usage / no command given.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


def default_runner(command, timeout):
    """Run command (argv list, no shell). Returns result dict."""
    started = time.monotonic()
    try:
        proc = subprocess.run(command, capture_output=True, text=True,
                              timeout=timeout, shell=False)
        return {"returncode": proc.returncode, "stdout": proc.stdout,
                "stderr": proc.stderr, "timed_out": False,
                "duration_sec": round(time.monotonic() - started, 6)}
    except subprocess.TimeoutExpired as exc:
        return {"returncode": None,
                "stdout": exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or ""),
                "stderr": exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or ""),
                "timed_out": True,
                "duration_sec": round(time.monotonic() - started, 6)}
    except OSError as exc:
        return {"returncode": None, "stdout": "", "stderr": str(exc),
                "timed_out": False, "duration_sec": round(time.monotonic() - started, 6)}


def is_completed(result, expect_output=""):
    if result.get("timed_out") or result.get("returncode") != 0:
        return False
    if expect_output and expect_output not in (result.get("stdout") or ""):
        return False
    return True


def run_with_retries(command, max_attempts=3, timeout=5.0, delay=0.5,
                     expect_output="", runner=None, sleep=None):
    """Run command up to max_attempts times; return summary dict.

    runner(command, timeout) -> result dict (injectable for tests).
    sleep(seconds) defaults to time.sleep (injectable/fakeable).
    """
    if not isinstance(command, (list, tuple)) or not command or not all(isinstance(x, str) and x for x in command):
        raise ValueError("command must be a non-empty argv list of strings")
    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be an int >= 1")
    if timeout is not None and timeout <= 0:
        raise ValueError("timeout must be > 0")
    if delay < 0:
        raise ValueError("delay must be >= 0")
    run = runner or default_runner
    wait = sleep if sleep is not None else time.sleep
    attempts = []
    completed = False
    for n in range(1, max_attempts + 1):
        result = run(list(command), timeout)
        done = is_completed(result, expect_output)
        attempts.append({"attempt": n, "command": list(command),
                         "returncode": result.get("returncode"),
                         "timed_out": bool(result.get("timed_out")),
                         "duration_sec": result.get("duration_sec"),
                         "stdout": result.get("stdout", ""),
                         "stderr": result.get("stderr", ""),
                         "completed": done})
        completed = done
        if done:
            break
        if n < max_attempts and delay:
            wait(delay)
    return {"command": list(command), "max_attempts": max_attempts,
            "timeout": timeout, "delay": delay,
            "attempts": attempts, "attempts_made": len(attempts),
            "completed": completed,
            "restore_completed": completed}


def write_log(summary, log_path):
    path = Path(log_path)
    if path.parent and str(path.parent):
        path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for attempt in summary["attempts"]:
            fh.write(json.dumps(attempt, sort_keys=True) + "\n")
        fh.write(json.dumps({"summary": True, "completed": summary["completed"],
                             "attempts_made": summary["attempts_made"]}, sort_keys=True) + "\n")
    return str(path)


def format_summary(summary):
    lines = []
    for a in summary["attempts"]:
        lines.append("attempt %d: completed=%s returncode=%s timed_out=%s duration=%ss" % (
            a["attempt"], a["completed"], a["returncode"], a["timed_out"], a["duration_sec"]))
        if a["stderr"]:
            lines.append("  stderr: %s" % a["stderr"].strip()[:200])
    lines.append("restore_completed: %s (%d attempt(s))" % (summary["completed"], summary["attempts_made"]))
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(description="Retry a cursor-restore command with a bounded timeout and log attempts.")
    p.add_argument("--max-attempts", type=int, default=3)
    p.add_argument("--timeout", type=float, default=5.0)
    p.add_argument("--delay", type=float, default=0.5)
    p.add_argument("--log", default=None, help="append JSON-lines attempt log to this path")
    p.add_argument("--expect-output", default="")
    p.add_argument("command", nargs=argparse.REMAINDER, help="-- CMD [ARG...]")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("usage: python3 cursor_restore_retry.py [--max-attempts N] [--timeout S] [--delay S] [--log PATH] -- CMD [ARG...]")
        return 2
    try:
        summary = run_with_retries(cmd, max_attempts=args.max_attempts, timeout=args.timeout,
                                   delay=args.delay, expect_output=args.expect_output)
    except ValueError as exc:
        print("error: %s" % exc)
        return 2
    if args.log:
        write_log(summary, args.log)
    print(format_summary(summary))
    return 0 if summary["completed"] else 1


if __name__ == "__main__":
    sys.exit(main())
