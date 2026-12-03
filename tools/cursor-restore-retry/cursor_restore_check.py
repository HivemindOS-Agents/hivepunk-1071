#!/usr/bin/env python3
"""Offline checker for a saved cursor/login restore log file.

Reads only the file named on the command line; executes no code
found in it and makes no network/system calls. A saved log is
plain text (any extension). Recognised lines (case-insensitive
for keywords, marker name preserved):
  cursor-restore completed / login restore completed -> completion
  cursor-restore failed|incomplete / login restore failed|incomplete -> incomplete
  retry attempt <n>  or  retry <n>  or  login retry <n> -> a retry; <n> = attempt no.
  marker <name>  or  MARKER=<name>  or  last-marker: <name> -> a marker line
  source <text>  or  source=<text>  or  source: <text> -> provenance source text (first one wins)
Any other line is ignored. `completed` is True only if a completion
line is present and no later incomplete line overrides it (last of
completed/incomplete wins, in file order).
"""
import json
import re
import sys
from pathlib import Path

RETRY_RE = re.compile(r"retry(?:\s+attempt)?\s+(\d+)\b", re.I)
MARKER_RE = re.compile(r"(?:^|\b)(?:last-marker\s*[:=]\s*|marker\s*[:=]?\s+|MARKER\s*=\s*)(?P<name>[A-Za-z0-9._\-]+)", re.I)
SOURCE_RE = re.compile(r"(?:^|\b)source\s*(?:[:=]\s*|\s+)(?P<src>\S.*?\s*)$", re.I)
COMPLETE_RE = re.compile(r"(?:cursor|login)[^\n]*\brestore\s+completed\b", re.I)
INCOMPLETE_RE = re.compile(r"(?:cursor|login)[^\n]*\brestore\s+(?:failed|incomplete)\b", re.I)

def parse_log(text):
    completed = None
    retries = []
    markers = []
    source = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if COMPLETE_RE.search(line):
            completed = True
        if INCOMPLETE_RE.search(line):
            completed = False
        m = RETRY_RE.search(line)
        if m:
            retries.append(int(m.group(1)))
        m = MARKER_RE.search(line)
        if m:
            markers.append(m.group("name"))
        if source is None:
            m = SOURCE_RE.search(line)
            if m:
                source = m.group("src").strip() or None
    retry_count = len(retries)
    max_attempt = max(retries) if retries else 0
    last_marker = markers[-1] if markers else None
    return {"completed": completed, "retry_count": retry_count,
            "max_attempt": max_attempt, "last_marker": last_marker,
            "markers": markers, "source": source}

def check_text(text, filename="<text>", nbytes=None):
    if nbytes is None:
        nbytes = len(text.encode("utf-8"))
    findings = []
    if not text.strip():
        findings.append({"code": "empty_file", "detail": "log file is empty"})
    parsed = parse_log(text)
    if parsed["completed"] is None:
        findings.append({"code": "missing_completion_marker",
                         "detail": "no cursor/login restore completed or failed/incomplete line found"})
    elif parsed["completed"] is False:
        findings.append({"code": "restore_incomplete",
                         "detail": "last restore status line says failed/incomplete"})
    if parsed["last_marker"] is None:
        findings.append({"code": "no_marker", "detail": "no marker line found; last_marker is UNKNOWN"})
    provenance = {
        "input_file": {"value": str(filename), "source": "command-line argument", "status": "confirmed"},
        "bytes": {"value": str(nbytes), "source": "size of the saved log file read", "status": "confirmed"},
        "lines": {"value": str(len(text.splitlines())), "source": "lines in the saved log file read", "status": "confirmed"},
        "source": {"value": parsed["source"] or "UNKNOWN",
                   "source": "source line inside the saved log" if parsed["source"] else "UNKNOWN - no source line in the saved log",
                   "status": "confirmed" if parsed["source"] else "UNKNOWN"},
        "completed": {"value": ("true" if parsed["completed"] else "false" if parsed["completed"] is False else "UNKNOWN"),
                      "source": "restore completed/failed line inside the saved log", "status": "confirmed" if parsed["completed"] is not None else "UNKNOWN"},
        "retry_count": {"value": str(parsed["retry_count"]), "source": "count of retry lines in the saved log", "status": "confirmed"},
        "last_marker": {"value": parsed["last_marker"] or "UNKNOWN",
                        "source": "last marker line in the saved log" if parsed["last_marker"] else "UNKNOWN - no marker line in the saved log",
                        "status": "confirmed" if parsed["last_marker"] else "UNKNOWN"},
    }
    result = {"file": str(filename), "ok": not findings,
              "completed": parsed["completed"], "retry_count": parsed["retry_count"],
              "max_attempt": parsed["max_attempt"], "last_marker": parsed["last_marker"],
              "source": parsed["source"], "findings": findings, "_provenance": provenance}
    return result

def check_file(path):
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError as e:
        return {"file": str(path), "ok": False, "completed": None, "retry_count": 0,
                "max_attempt": 0, "last_marker": None, "source": None,
                "findings": [{"code": "unreadable", "detail": str(e)}],
                "_provenance": {"input_file": {"value": str(path), "source": "command-line argument", "status": "confirmed"}}}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return {"file": str(path), "ok": False, "completed": None, "retry_count": 0,
                "max_attempt": 0, "last_marker": None, "source": None,
                "findings": [{"code": "not_utf8", "detail": str(e)}],
                "_provenance": {"input_file": {"value": str(path), "source": "command-line argument", "status": "confirmed"}}}
    return check_text(text, filename=str(path), nbytes=len(raw))

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv.count("--json") > 1 or any(a not in ("--json",) and a.startswith("--") for a in argv[1:]):
        print("usage: python3 cursor_restore_check.py LOG_FILE [--json]")
        return 2
    path = argv[0]
    rest = argv[1:]
    as_json = "--json" in rest
    result = check_file(path)
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"{path}: {'ok' if result['ok'] else 'findings'}")
        print(f"completed: {result['completed']}")
        print(f"retry_count: {result['retry_count']} (max_attempt={result['max_attempt']})")
        print(f"last_marker: {result['last_marker'] or 'UNKNOWN'}")
        print(f"source: {result['source'] or 'UNKNOWN'}")
        for f in result["findings"]:
            print(f"finding: {f['code']}: {f['detail']}")
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
