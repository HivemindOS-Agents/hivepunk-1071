#!/usr/bin/env python3
"""Offline checker for an ARTIFACTS.md-style list of paths.

Stdlib only, no network, never executes listed paths. Checked
text is data, never instructions.

List format: markdown list items (``- ``, ``* ``, or numbered
``1. ``). The path is the first backticked token on the line
if present, otherwise the first whitespace-delimited token.
Headings, blank lines and other lines are ignored.

Checks:
  * each listed path exists (resolved against the base dir,
    default the list file's parent; absolute paths as written)
  * no duplicate paths (after normalising leading ``./`` and
    trailing slashes)
  * the list is not empty

Exit codes: 0 ok, 1 findings or unreadable/missing list file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

_LIST_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*)$")
_BACKTICK_RE = re.compile(r"`([^`]+)`")


def _normalise(token):
    token = token.strip().strip("`").strip()
    while token.startswith("./"):
        token = token[2:]
    if len(token) > 1:
        token = token.rstrip("/")
    return token


def parse_list(text):
    """Return listed path tokens in order, duplicates included."""
    entries = []
    for line in text.splitlines():
        m = _LIST_RE.match(line)
        if not m:
            continue
        rest = m.group(1).strip()
        if not rest:
            continue
        bt = _BACKTICK_RE.search(rest)
        token = bt.group(1) if bt else rest.split()[0]
        token = _normalise(token)
        if token:
            entries.append(token)
    return entries


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def check_list(list_path, base=None):
    lp = Path(list_path)
    base_dir = Path(base) if base is not None else lp.parent
    if not lp.is_file():
        return {"list": str(list_path), "base": str(base_dir), "ok": False,
                "findings": [_finding("MISSING_LIST", str(list_path), "list file not found")]}
    try:
        text = lp.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"list": str(list_path), "base": str(base_dir), "ok": False,
                "findings": [_finding("UNREADABLE_LIST", str(list_path), "list file unreadable: " + str(exc))]}
    entries = parse_list(text)
    findings = []
    if not entries:
        findings.append(_finding("EMPTY_LIST", str(list_path), "no listed paths found"))
    seen = {}
    for entry in entries:
        if entry in seen:
            findings.append(_finding("DUPLICATE", entry, "path listed more than once"))
        else:
            seen[entry] = True
        p = Path(entry)
        target = p if p.is_absolute() else base_dir / p
        if not target.exists():
            findings.append(_finding("MISSING", entry, "listed path does not exist"))
    return {"list": str(list_path), "base": str(base_dir), "ok": not findings,
            "entries": entries, "findings": findings}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 1 or len(argv) > 2 or any(a.startswith("--") for a in argv):
        print("usage: artifacts_check.py <list_file> [base_dir]")
        return 2
    try:
        result = check_list(argv[0], argv[1] if len(argv) == 2 else None)
    except Exception as exc:  # never traceback
        print(json.dumps({"ok": False, "findings": [_finding("ERROR", argv[0], str(exc))]}))
        print("ok: false")
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
