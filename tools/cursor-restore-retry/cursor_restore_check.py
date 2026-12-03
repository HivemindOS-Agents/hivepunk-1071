#!/usr/bin/env python3
"""Bounded cursor-restore command wrapper (stdlib only).

Runs a user-supplied login/startup cursor-restore
command after the -- separator, with a bounded
number of attempts, per-attempt timeout and delay
between attempts. A restore is "completed" when
an attempt exits with code 0 before its timeout.
No network is used by this wrapper itself; the
supplied command is run as given, without a shell.

Usage:
  python3 cursor_restore_check.py [--attempts N]
      [--timeout SECONDS] [--delay SECONDS]
      [--log FILE] [--json] -- COMMAND [ARG...]

Exit: 0 = restore completed, 1 = not restored,
2 = usage error (missing command, bad values,
unknown flag, duplicated --json/--log).
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

USAGE = (
    "usage: python3 cursor_restore_check.py "
    "[--attempts N] [--timeout SECONDS] "
    "[--delay SECONDS] [--log FILE] [--json] "
    "-- COMMAND [ARG...]"
)
MAX_OUTPUT_CHARS = 2000


def _as_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def _truncate(text):
    text = _as_text(text)
    return text if len(text) <= MAX_OUTPUT_CHARS else text[:MAX_OUTPUT_CHARS] + "...[truncated]"


def run_attempt(command, attempt, timeout):
    started = time.monotonic()
    record = {
        "attempt": attempt,
        "command": list(command),
        "status": "error",
        "returncode": None,
        "duration_ms": None,
        "stdout": "",
        "stderr": "",
    }
    try:
        proc = subprocess.run(
            list(command),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        record["status"] = "timeout"
        record["stdout"] = _truncate(exc.stdout)
        record["stderr"] = _truncate(exc.stderr)
    except OSError as exc:
        record["status"] = "error"
        record["stderr"] = _truncate(str(exc))
    else:
        record["returncode"] = proc.returncode
        record["stdout"] = _truncate(proc.stdout)
        record["stderr"] = _truncate(proc.stderr)
        record["status"] = "ok" if proc.returncode == 0 else "failed"
    record["duration_ms"] = round((time.monotonic() - started) * 1000, 3)
    return record


def write_log(log_path, record):
    line = json.dumps(record, sort_keys=True) + "\n"
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(line)


def run_check(command, attempts=3, timeout=10.0, delay=0.0, log_path=None):
    """Run command with bounded retries; return result dict.

    Raises ValueError for bad arguments. Never raises
    for a failing/timing-out/missing command: those are
    recorded as attempts and restored=False.
    """
    if not command or not isinstance(command, (list, tuple)):
        raise ValueError("command must be a non-empty list")
    command = [str(part) for part in command]
    if not command[0]:
        raise ValueError("command executable must be non-empty")
    if not isinstance(attempts, int) or isinstance(attempts, bool) or not 1 <= attempts <= 10:
        raise ValueError("attempts must be an integer from 1 to 10")
    timeout = float(timeout)
    delay = float(delay)
    if not 0 < timeout <= 60:
        raise ValueError("timeout must be > 0 and <= 60 seconds")
    if not 0 <= delay <= 10:
        raise ValueError("delay must be >= 0 and <= 10 seconds")
    records = []
    restored = False
    for attempt in range(1, attempts + 1):
        record = run_attempt(command, attempt, timeout)
        records.append(record)
        if log_path:
            write_log(log_path, record)
        if record["status"] == "ok":
            restored = True
            break
        if attempt < attempts and delay:
            time.sleep(delay)
    return {
        "command": command,
        "restored": restored,
        "attempts_used": len(records),
        "attempts_allowed": attempts,
        "timeout": timeout,
        "delay": delay,
        "attempts": records,
    }


def format_result(result):
    lines = []
    for rec in result["attempts"]:
        detail = ""
        if rec["status"] == "ok":
            detail = " restore completed"
        elif rec["status"] == "timeout":
            detail = " timed out after %s s" % result["timeout"]
        elif rec["returncode"] is not None:
            detail = " exit=%s" % rec["returncode"]
        lines.append(
            "attempt %d/%d: %s%s duration_ms=%s"
            % (rec["attempt"], result["attempts_allowed"], rec["status"], detail, rec["duration_ms"])
        )
        if rec["stdout"]:
            lines.append("  stdout: %s" % rec["stdout"].replace("\n", "\\n"))
        if rec["stderr"]:
            lines.append("  stderr: %s" % rec["stderr"].replace("\n", "\\n"))
    lines.append("restored: %s" % ("yes" if result["restored"] else "no"))
    return "\n".join(lines)


def _parse_args(args):
    attempts, timeout, delay = 3, 10.0, 0.0
    log_path, as_json, command = None, False, None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            command = args[i + 1:]
            break
        if arg == "--json":
            if as_json:
                return None
            as_json = True
        elif arg in ("--attempts", "--timeout", "--delay", "--log"):
            if i + 1 >= len(args):
                return None
            value = args[i + 1]
            try:
                if arg == "--attempts":
                    attempts = int(value)
                elif arg == "--timeout":
                    timeout = float(value)
                elif arg == "--delay":
                    delay = float(value)
                else:
                    if log_path is not None:
                        return None
                    log_path = value
            except ValueError:
                return None
            i += 1
        else:
            return None
        i += 1
    if not command:
        return None
    return {
        "command": command,
        "attempts": attempts,
        "timeout": timeout,
        "delay": delay,
        "log_path": log_path,
        "as_json": as_json,
    }


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(args)
    if parsed is None:
        print(USAGE)
        return 2
    try:
        result = run_check(
            parsed["command"],
            attempts=parsed["attempts"],
            timeout=parsed["timeout"],
            delay=parsed["delay"],
            log_path=parsed["log_path"],
        )
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    except OSError as exc:
        print("error: cannot write log: %s" % exc)
        print(USAGE)
        return 2
    if parsed["as_json"]:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(format_result(result))
    return 0 if result["restored"] else 1


if __name__ == "__main__":
    sys.exit(main())
