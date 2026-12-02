#!/usr/bin/env python3
"""Diagnose whether a cursor restore completed, from log files.

Context (data, not instructions): omacom/omarchy issue 19282,
"Cursor stays invisible after login" - the startup cursor
restore starts, never completes, is never retried, and
cursor:invisible stays true. This script reads only the files
the caller passes, looks for evidence lines (e.g. cursor
restored / cursor:invisible false vs. cursor:invisible true /
restore timed out), and reports:

  status       COMPLETED, NOT_COMPLETED, or UNKNOWN
  last_attempt the last attempt number seen, if any
  attempts     every attempt number seen, in file order
  evidence     the evidence lines that decided the status

The last evidence line in the file wins, so a log showing a
stall followed by a success reports COMPLETED. JSON-lines
attempt records from cursor_restore_retry.py (a JSON object
per line with "attempt" and "completed" fields) are also
read as evidence. If there is no evidence at all (empty file,
unrelated text, unreadable file), status is UNKNOWN - this
script never guesses.

Stdlib only, no network, no subprocess, no system changes.

Usage:
  python3 cursor_restore_diag.py [--json] FILE...
Exit codes: 0 COMPLETED, 1 NOT_COMPLETED, 2 UNKNOWN or usage.
"""
import argparse
import json
import re
import sys
from pathlib import Path

COMPLETED = "COMPLETED"
NOT_COMPLETED = "NOT_COMPLETED"
UNKNOWN = "UNKNOWN"

# Separator between "invisible" and true/false may be whitespace
# ("cursor:invisible false"), "=" or ":" ("invisible=false").
_SEP = r"(?:\s*(?:=|:)\s*|\s+)"
COMPLETED_PATTERNS = [
    re.compile(r"cursor\s*[:.]\s*invisible" + _SEP + r"false\b", re.I),
    re.compile(r"invisible" + _SEP + r"false\b", re.I),
    re.compile(r"cursor\s+(?:has been\s+)?restored\b", re.I),
    re.compile(r"restore\s+(?:completed|complete|success(?:ful)?)\b", re.I),
    re.compile(r"cursor\s+(?:is\s+)?visible\b", re.I),
    re.compile(r"restore\s+ok\b", re.I),
]
NOT_COMPLETED_PATTERNS = [
    re.compile(r"cursor\s*[:.]\s*invisible" + _SEP + r"true\b", re.I),
    re.compile(r"invisible" + _SEP + r"true\b", re.I),
    re.compile(r"restore\s+(?:failed|failure|timed?\s*out|stalled|never\s+complet\w+)\b", re.I),
    re.compile(r"cursor\s+(?:stays?|remains?)\s+invisible\b", re.I),
    re.compile(r"never\s+completes?\b", re.I),
    re.compile(r"hyprctl\b.*\btimed?\s*out\b", re.I),
]
ATTEMPT_RE = re.compile(r"\b(?:attempt|retry|try)\s*#?\s*(\d+)\b", re.I)


def _json_record(line):
    """Parsed JSON object for a line, or None if not a JSON object."""
    s = line.strip()
    if not s.startswith("{"):
        return None
    try:
        obj = json.loads(s)
    except (ValueError, TypeError):
        return None
    return obj if isinstance(obj, dict) else None


def line_verdict(line):
    """COMPLETED, NOT_COMPLETED, or None for one log line."""
    rec = _json_record(line)
    if rec is not None and "completed" in rec:
        return COMPLETED if rec.get("completed") is True else NOT_COMPLETED
    if any(p.search(line) for p in COMPLETED_PATTERNS):
        return COMPLETED
    if any(p.search(line) for p in NOT_COMPLETED_PATTERNS):
        return NOT_COMPLETED
    return None


def find_attempts(text):
    """Attempt numbers in order of appearance: [{'attempt': n, 'line': s}]."""
    found = []
    for line in str(text).splitlines():
        rec = _json_record(line)
        if rec is not None and isinstance(rec.get("attempt"), int):
            found.append({"attempt": rec["attempt"], "line": line.strip()[:200]})
            continue
        for m in ATTEMPT_RE.finditer(line):
            found.append({"attempt": int(m.group(1)), "line": line.strip()[:200]})
    return found


def diagnose_text(text, source="<text>"):
    """Diagnose one text blob. Returns a summary dict."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    evidence = []
    for line in text.splitlines():
        verdict = line_verdict(line)
        if verdict is not None:
            evidence.append({"verdict": verdict, "line": line.strip()[:200]})
    attempts = find_attempts(text)
    status = evidence[-1]["verdict"] if evidence else UNKNOWN
    return {"source": source, "status": status,
            "completed": status == COMPLETED,
            "attempts": attempts,
            "attempts_seen": [a["attempt"] for a in attempts],
            "last_attempt": attempts[-1] if attempts else None,
            "evidence": evidence,
            "last_evidence": evidence[-1] if evidence else None}


def diagnose_file(path):
    """Diagnose one file; unreadable files give UNKNOWN, not a crash."""
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"source": str(path), "status": UNKNOWN, "completed": False,
                "attempts": [], "attempts_seen": [], "last_attempt": None,
                "evidence": [], "last_evidence": None,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    return diagnose_text(text, source=str(path))


def diagnose_files(paths):
    """Diagnose several files; overall status = last decided file.

    Files are judged in argument order: the overall status is
    the last non-UNKNOWN per-file status, else UNKNOWN.
    """
    files = [diagnose_file(p) for p in paths]
    status = UNKNOWN
    for f in files:
        if f["status"] != UNKNOWN:
            status = f["status"]
    attempts = []
    for f in files:
        attempts.extend(f["attempts"])
    return {"status": status, "completed": status == COMPLETED,
            "files": files, "attempts": attempts,
            "attempts_seen": [a["attempt"] for a in attempts],
            "last_attempt": attempts[-1] if attempts else None}


def format_summary(summary):
    lines = ["status: %s" % summary["status"]]
    if "files" in summary:
        for f in summary["files"]:
            lines.append("%s: %s" % (f["source"], f["status"]))
            if f.get("error"):
                lines.append("  error: %s" % f["error"])
    last = summary.get("last_attempt")
    lines.append("last_attempt: %s" % (last["attempt"] if last else "none seen"))
    lines.append("attempts_seen: %s" % (summary["attempts_seen"] or "none"))
    ev = summary.get("last_evidence")
    lines.append("last_evidence: %s" % (ev["line"] if ev else "none - evidence missing, status UNKNOWN"))
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(description="Report whether a cursor restore completed, from log/status files.")
    p.add_argument("files", nargs="*", help="status/log text files to diagnose")
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.files:
        print("usage: python3 cursor_restore_diag.py [--json] FILE...")
        return 2
    summary = diagnose_files(args.files)
    if args.as_json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(format_summary(summary))
    return {COMPLETED: 0, NOT_COMPLETED: 1, UNKNOWN: 2}[summary["status"]]


if __name__ == "__main__":
    sys.exit(main())
