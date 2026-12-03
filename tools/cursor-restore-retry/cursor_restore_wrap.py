#!/usr/bin/env python3
"""Offline cursor-restore retry wrapper (stdlib only).

Runs a supplied restore command with bounded retry:
  - --attempts N: total attempts (default 3, >=1)
  - --backoff SECONDS: base delay between attempts
    (default 1.0, >=0); delay doubles each retry:
    backoff, 2*backoff, 4*backoff, ...
  - --log PATH: timestamped attempt log file
    (default: cursor-restore.log in the cwd)
  - --timeout SECONDS: optional per-attempt timeout

The command after `--` is run directly (no shell).
Its stdout/stderr are inherited so the caller sees
restore output as it happens; the log records the
attempt number, UTC ISO-8601 timestamp, exit code,
duration, and a one-line outcome per attempt.

Exit: 0 = restore succeeded, 1 = retries exhausted
(including a missing executable, logged as 127),
2 = usage error. No network, read-only apart from
the log file it writes.

Usage: python3 cursor_restore_wrap.py [--attempts N]
       [--backoff SECONDS] [--log PATH]
       [--timeout SECONDS] -- COMMAND [ARGS...]
"""
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_ATTEMPTS = 3
DEFAULT_BACKOFF = 1.0
DEFAULT_LOG = "cursor-restore.log"
MISSING_EXIT = 127


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _validate(attempts, backoff, command, timeout=None):
    if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 1:
        raise ValueError("attempts must be an integer >= 1")
    if not isinstance(backoff, (int, float)) or isinstance(backoff, bool) or backoff < 0:
        raise ValueError("backoff must be a number >= 0")
    if not isinstance(command, (list, tuple)) or not command or not all(isinstance(c, str) and c for c in command):
        raise ValueError("command must be a non-empty list of non-empty strings")
    if timeout is not None and (not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0):
        raise ValueError("timeout must be a number > 0")


def _log_line(log_path, text):
    if log_path is not None:
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def run_restore(command, attempts=DEFAULT_ATTEMPTS, backoff=DEFAULT_BACKOFF,
                log_path=DEFAULT_LOG, timeout=None, runner=None, sleeper=None):
    """Run command with bounded retry; return result dict.

    runner(cmd, timeout) -> exit code (default
    subprocess.run). sleeper(seconds) defaults to
    time.sleep. Raises ValueError on bad input.
    """
    _validate(attempts, backoff, command, timeout)
    cmd = list(command)
    if runner is None:
        def runner(c, timeout=None):
            try:
                return subprocess.run(c, timeout=timeout).returncode
            except FileNotFoundError:
                return MISSING_EXIT
            except subprocess.TimeoutExpired:
                return MISSING_EXIT
    if sleeper is None:
        sleeper = time.sleep
    log_path = str(log_path) if log_path is not None else None
    if log_path is not None:
        _log_line(log_path, "%s start: command=%r attempts=%d backoff=%s timeout=%s" % (
            _now(), cmd, attempts, backoff, timeout))
    attempts_made = 0
    last_code = None
    for attempt in range(1, attempts + 1):
        attempts_made = attempt
        started = time.monotonic()
        try:
            code = runner(cmd, timeout)
        except OSError as exc:
            code = MISSING_EXIT
            note = "os_error=%s" % exc
        else:
            note = ""
        last_code = code
        duration = round(time.monotonic() - started, 3)
        outcome = "success" if code == 0 else "failed"
        _log_line(log_path, ("%s attempt %d/%d: exit=%s duration=%.3fs outcome=%s %s" % (
            _now(), attempt, attempts, code, duration, outcome, note)).rstrip())
        if code == 0:
            if log_path is not None:
                _log_line(log_path, "%s done: success after %d attempt(s)" % (_now(), attempts_made))
            return {"ok": True, "exit_code": 0, "attempts_made": attempts_made,
                    "command": cmd, "log": log_path}
        if attempt < attempts:
            delay = backoff * (2 ** (attempt - 1))
            _log_line(log_path, "%s retry in %ss" % (_now(), delay))
            if delay:
                sleeper(delay)
    if log_path is not None:
        _log_line(log_path, "%s done: exhausted after %d attempt(s), last_exit=%s" % (
            _now(), attempts_made, last_code))
    return {"ok": False, "exit_code": 1, "attempts_made": attempts_made,
            "last_attempt_exit": last_code, "command": cmd, "log": log_path}


def format_result(result):
    if result["ok"]:
        return "ok: restore succeeded after %d attempt(s)" % result["attempts_made"]
    return "error: retries exhausted after %d attempt(s), last_exit=%s" % (
        result["attempts_made"], result.get("last_attempt_exit"))


USAGE = ("usage: python3 cursor_restore_wrap.py [--attempts N] "
         "[--backoff SECONDS] [--log PATH] [--timeout SECONDS] "
         "-- COMMAND [ARGS...]")


def _parse(argv):
    args = list(argv)
    if "--" not in args:
        raise ValueError("missing -- separator")
    sep = args.index("--")
    opts, command = args[:sep], args[sep + 1:]
    attempts, backoff, log_path, timeout = DEFAULT_ATTEMPTS, DEFAULT_BACKOFF, DEFAULT_LOG, None
    i = 0
    while i < len(opts):
        a = opts[i]
        if a == "--attempts":
            i += 1
            if i >= len(opts):
                raise ValueError("--attempts needs a value")
            attempts = int(opts[i])
        elif a.startswith("--attempts="):
            attempts = int(a[len("--attempts="):])
        elif a == "--backoff":
            i += 1
            if i >= len(opts):
                raise ValueError("--backoff needs a value")
            backoff = float(opts[i])
        elif a.startswith("--backoff="):
            backoff = float(a[len("--backoff="):])
        elif a == "--log":
            i += 1
            if i >= len(opts):
                raise ValueError("--log needs a value")
            log_path = opts[i]
        elif a.startswith("--log="):
            log_path = a[len("--log="):]
        elif a == "--timeout":
            i += 1
            if i >= len(opts):
                raise ValueError("--timeout needs a value")
            timeout = float(opts[i])
        elif a.startswith("--timeout="):
            timeout = float(a[len("--timeout="):])
        elif a in ("-h", "--help"):
            raise ValueError("help")
        else:
            raise ValueError("unknown option %r" % a)
        i += 1
    _validate(attempts, backoff, command, timeout)
    if not log_path:
        raise ValueError("--log must be non-empty")
    return attempts, backoff, log_path, timeout, command


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        attempts, backoff, log_path, timeout, command = _parse(args)
    except (ValueError, TypeError):
        print(USAGE)
        return 2
    try:
        result = run_restore(command, attempts=attempts, backoff=backoff,
                             log_path=log_path, timeout=timeout)
    except ValueError:
        print(USAGE)
        return 2
    except OSError as exc:
        print("error: cannot write log %s: %s" % (log_path, exc))
        return 1
    print(format_result(result))
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
