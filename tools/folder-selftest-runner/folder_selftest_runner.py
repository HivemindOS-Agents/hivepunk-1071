#!/usr/bin/env python3
"""Run each given tool folder's self_test.py alone and report pass/fail.

Stdlib only, offline. Each folder is run in its own subprocess:
  [sys.executable, 'self_test.py']  with cwd=<that folder>
and a per-folder timeout (--timeout seconds, default 60).
Only folders named on the command line are run; nothing is
searched for, repaired, or edited. A folder's self-test is
data/code belonging to that folder -- it is executed only
because the caller named that folder.

Usage:
  python3 folder_selftest_runner.py [--timeout N] [--json] FOLDER [FOLDER ...]

Output rows, in the order folders were given:
  folder    path as given on the command line
  status    pass | fail | missing | timeout | error
  returncode  self-test exit code, or empty (JSON: null) when none
  seconds   wall time for the subprocess, rounded to 3 decimals
  detail    last non-empty output line (stdout+stderr), truncated
Text output is CSV: folder,status,returncode,seconds,detail
--json output: {"rows":[{folder,status,returncode,seconds,detail}],
                 "summary":{total,pass,fail},"clean":bool}
Statuses: pass = exit 0; fail = non-zero exit; missing = folder
absent/not a directory or no self_test.py in it; timeout = exceeded
--timeout and was killed; error = could not start the subprocess.
Exit 0 all pass, 1 any fail/missing/timeout/error, 2 usage
(no folders, bad --timeout, unknown arguments).
"""
import argparse
import csv
import io
import json
import subprocess
import sys
import time
from pathlib import Path


def _tail_detail(text):
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    detail = lines[-1] if lines else ""
    if len(detail) > 240:
        detail = detail[:237] + "..."
    return detail


def run_one(folder, timeout=60):
    """Run one folder's self_test.py alone; return a result row dict."""
    path = Path(folder)
    start = time.monotonic()
    def elapsed():
        return round(time.monotonic() - start, 3)
    script = path / "self_test.py"
    if not path.is_dir():
        return {"folder": str(folder), "status": "missing", "returncode": None,
                "seconds": elapsed(), "detail": "folder not found or not a directory"}
    if not script.is_file():
        return {"folder": str(folder), "status": "missing", "returncode": None,
                "seconds": elapsed(), "detail": "no self_test.py in folder"}
    try:
        proc = subprocess.run([sys.executable, "self_test.py"], cwd=str(path),
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        combined = ""
        if exc.stdout:
            combined += exc.stdout.decode() if isinstance(exc.stdout, bytes) else str(exc.stdout)
        if exc.stderr:
            combined += exc.stderr.decode() if isinstance(exc.stderr, bytes) else str(exc.stderr)
        detail = _tail_detail(combined) or ("timed out after %s s" % (timeout,))
        return {"folder": str(folder), "status": "timeout", "returncode": None,
                "seconds": elapsed(), "detail": detail}
    except (OSError, ValueError) as exc:
        return {"folder": str(folder), "status": "error", "returncode": None,
                "seconds": elapsed(), "detail": str(exc)[:240]}
    status = "pass" if proc.returncode == 0 else "fail"
    detail = _tail_detail((proc.stdout or "") + "\n" + (proc.stderr or ""))
    return {"folder": str(folder), "status": status, "returncode": proc.returncode,
            "seconds": elapsed(), "detail": detail}


def run_many(folders, timeout=60):
    rows = [run_one(f, timeout=timeout) for f in folders]
    passed = sum(1 for r in rows if r["status"] == "pass")
    return {"rows": rows,
            "summary": {"total": len(rows), "pass": passed, "fail": len(rows) - passed},
            "clean": passed == len(rows)}


def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["folder", "status", "returncode", "seconds", "detail"])
    for r in result["rows"]:
        w.writerow([r["folder"], r["status"],
                    "" if r["returncode"] is None else str(r["returncode"]),
                    "%.3f" % float(r["seconds"]), r["detail"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Run each given folder's self_test.py alone and report pass/fail per folder.")
    p.add_argument("folders", nargs="*", metavar="FOLDER", help="tool folder(s) containing self_test.py, in report order")
    p.add_argument("--timeout", type=float, default=60.0, metavar="SECONDS",
                   help="per-folder timeout in seconds (default 60); must be > 0")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if not args.folders:
        print("error: at least one FOLDER is required", file=sys.stderr)
        return 2
    if not (args.timeout > 0):
        print("error: --timeout must be > 0", file=sys.stderr)
        return 2
    result = run_many(args.folders, timeout=args.timeout)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
