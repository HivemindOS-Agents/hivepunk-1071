#!/usr/bin/env python3
"""Bounded-retry wrapper for a cursor-restore command.

Reads a JSON plan naming an argv-list command (as a
login/startup cursor-restore step would use), runs it at
most max_attempts times with a per-attempt timeout, and
appends a JSON-lines completion log. Stdlib only, no
network, no shell (argv list only, never shell=True).

This module never invents a cursor-restore command: the
command comes only from the plan file the caller supplies.
Running it against a real system command is the caller's
choice after reviewing the plan; the self-test uses only
throwaway fixture scripts.

Exit codes: 0 completed, 1 failed/gave up, 2 usage/invalid.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

MAX_ATTEMPTS_LIMIT = 10
TIMEOUT_LIMIT = 60.0
DELAY_LIMIT = 10.0
DEFAULTS = {
    "name": "cursor-restore",
    "max_attempts": 3,
    "timeout_s": 10.0,
    "retry_delay_s": 0.5,
    "success_exit_codes": [0],
}


class PlanError(ValueError):
    pass


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_plan(raw):
    """Return a normalised plan dict or raise PlanError."""
    if not isinstance(raw, dict):
        raise PlanError("plan must be a JSON object")
    plan = dict(DEFAULTS)
    plan.update(raw)
    command = plan.get("command")
    if (not isinstance(command, list) or not command
            or not all(isinstance(part, str) and part for part in command)):
        raise PlanError("command must be a non-empty argv list of strings (no shell string)")
    attempts = plan.get("max_attempts")
    if (not isinstance(attempts, int) or isinstance(attempts, bool)
            or not 1 <= attempts <= MAX_ATTEMPTS_LIMIT):
        raise PlanError("max_attempts must be an integer 1..%d" % MAX_ATTEMPTS_LIMIT)
    timeout = plan.get("timeout_s")
    if not _is_number(timeout) or not 0.1 <= timeout <= TIMEOUT_LIMIT:
        raise PlanError("timeout_s must be a number 0.1..%s" % TIMEOUT_LIMIT)
    delay = plan.get("retry_delay_s")
    if not _is_number(delay) or not 0 <= delay <= DELAY_LIMIT:
        raise PlanError("retry_delay_s must be a number 0..%s" % DELAY_LIMIT)
    codes = plan.get("success_exit_codes")
    if (not isinstance(codes, list) or not codes
            or not all(isinstance(c, int) and not isinstance(c, bool) and 0 <= c <= 255 for c in codes)):
        raise PlanError("success_exit_codes must be a non-empty list of ints 0..255")
    name = plan.get("name")
    if not isinstance(name, str) or not name.strip():
        raise PlanError("name must be a non-empty string")
    plan["name"] = name.strip()
    plan["command"] = list(command)
    plan["timeout_s"] = float(timeout)
    plan["retry_delay_s"] = float(delay)
    plan["success_exit_codes"] = list(codes)
    return plan


def load_plan(path):
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise PlanError("cannot read plan %s: %s" % (path, exc))
    except ValueError as exc:
        raise PlanError("plan %s is not valid JSON: %s" % (path, exc))
    return validate_plan(raw)


def _append_log(log_path, record):
    if not log_path:
        return
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def run_once(plan, timeout_s=None):
    """Run the command once; return (exit_code, timed_out, duration_ms)."""
    timeout = plan["timeout_s"] if timeout_s is None else timeout_s
    start = time.monotonic()
    try:
        proc = subprocess.run(plan["command"], shell=False,
                              timeout=timeout, capture_output=True, text=True)
        duration = int((time.monotonic() - start) * 1000)
        return proc.returncode, False, duration
    except subprocess.TimeoutExpired:
        duration = int((time.monotonic() - start) * 1000)
        return None, True, duration
    except OSError:
        duration = int((time.monotonic() - start) * 1000)
        return None, False, duration


def run_plan(plan, log_path=None, dry_run=False, sleep=time.sleep):
    """Execute the bounded retry loop; return a result dict."""
    plan = validate_plan(plan)
    attempts = []
    if dry_run:
        record = {"event": "planned", "name": plan["name"],
                  "command": plan["command"], "max_attempts": plan["max_attempts"],
                  "timeout_s": plan["timeout_s"], "dry_run": True}
        _append_log(log_path, record)
        return {"status": "planned", "name": plan["name"],
                "attempts": attempts, "final_exit_code": None}
    final_code = None
    status = "failed"
    for number in range(1, plan["max_attempts"] + 1):
        code, timed_out, duration = run_once(plan)
        final_code = code
        attempt = {"event": "attempt", "name": plan["name"],
                   "attempt": number, "exit_code": code,
                   "timed_out": timed_out, "duration_ms": duration}
        attempts.append(attempt)
        _append_log(log_path, attempt)
        if code in plan["success_exit_codes"]:
            status = "completed"
            break
        if number < plan["max_attempts"] and plan["retry_delay_s"]:
            sleep(plan["retry_delay_s"])
    _append_log(log_path, {"event": status, "name": plan["name"],
                           "attempts": len(attempts),
                           "final_exit_code": final_code})
    return {"status": status, "name": plan["name"],
            "attempts": attempts, "final_exit_code": final_code}


def build_parser():
    parser = argparse.ArgumentParser(
        description="Run a cursor-restore command with bounded retry and a completion log.")
    parser.add_argument("plan", help="JSON plan file naming the argv-list command")
    parser.add_argument("--log", default=None, help="completion log file (JSON lines, appended)")
    parser.add_argument("--dry-run", action="store_true", help="validate and log only; do not execute")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        plan = load_plan(args.plan)
    except PlanError as exc:
        print("error: %s" % exc)
        return 2
    result = run_plan(plan, log_path=args.log, dry_run=args.dry_run)
    print(json.dumps({"status": result["status"], "name": result["name"],
                      "attempts": len(result["attempts"]),
                      "final_exit_code": result["final_exit_code"]}, sort_keys=True))
    return 0 if result["status"] in ("completed", "planned") else 1


if __name__ == "__main__":
    sys.exit(main())
