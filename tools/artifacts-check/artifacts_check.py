#!/usr/bin/env python3
"""Offline checker for ARTIFACTS.md files.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

Entries start with '- ' and continue with indented
'Label: value' lines. Each entry needs a name, a public
URL (http(s)), a verification command, and a self-test
result containing passed/failed/ok/fail.

With --summary the CLI also prints total_entries and a
count per finding code, including zeroes for known
codes, for ok and bad files alike. Counts cover
finding codes found; known codes appear with 0 when
absent, other codes follow in sorted order.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

KNOWN_CODES = ("MALFORMED", "MISSING_URL", "BAD_URL",
               "MISSING_VERIFICATION", "MISSING_SELFTEST")
URL_RE = re.compile(r"^https?://\S+$", re.I)
ENTRY_RE = re.compile(r"^-\s*(.*)$")
FIELD_RE = re.compile(r"^\s+([A-Za-z][A-Za-z0-9 -]*):\s*(.*)$")
RESULT_RE = re.compile(r"\b(passed|failed|ok|fail)\b", re.I)
USAGE = "usage: artifacts_check.py [--summary] <ARTIFACTS.md>"

FIELD_ALIASES = {
    "name": "name",
    "url": "url",
    "public url": "url",
    "verification": "verification",
    "verification command": "verification",
    "self-test": "selftest",
    "selftest": "selftest",
    "self-test result": "selftest",
    "result": "selftest",
}


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def parse_entries(text):
    """Parse entries from markdown text.

    Returns (entries, global_findings). Each entry is
    {name, fields, malformed, line}. A nameless entry
    (empty title and no Name field), an unrecognised
    continuation line, or no entries at all is MALFORMED.
    """
    entries = []
    current = None
    for raw in text.splitlines():
        m = ENTRY_RE.match(raw)
        if m:
            current = {"title": m.group(1).strip(), "fields": {},
                       "malformed": False, "details": []}
            entries.append(current)
            continue
        if current is None or not raw.strip():
            continue
        if raw[:1].isspace():
            fm = FIELD_RE.match(raw)
            if not fm:
                current["malformed"] = True
                current["details"].append("unrecognised continuation line")
                continue
            label = fm.group(1).strip().lower()
            value = fm.group(2).strip()
            key = FIELD_ALIASES.get(label)
            if key is None:
                current["malformed"] = True
                current["details"].append("unrecognised label: " + label)
            else:
                current["fields"][key] = value
            continue
    global_findings = []
    if not entries:
        global_findings.append(_finding("MALFORMED", None,
                                        "file contains no artifact entries"))
    for i, entry in enumerate(entries):
        entry["name"] = entry["fields"].get("name", "") or entry["title"]
        entry["index"] = i
    return entries, global_findings


def summarize(entries, findings):
    by_code = {code: 0 for code in KNOWN_CODES}
    for f in findings:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    ordered = {}
    for code in KNOWN_CODES:
        ordered[code] = by_code[code]
    for code in sorted(by_code):
        if code not in ordered:
            ordered[code] = by_code[code]
    return {"total_entries": len(entries), "by_code": ordered}


def check_entries(entries, global_findings):
    findings = list(global_findings)
    for entry in entries:
        field = "entries[%d]" % entry["index"]
        name = entry["name"]
        if name:
            field = "entries[%d] (%s)" % (entry["index"], name)
        if entry["malformed"] or not name:
            detail = "; ".join(entry["details"]) if entry["details"] else "entry has no name"
            if not name and not entry["details"]:
                detail = "entry has no name"
            findings.append(_finding("MALFORMED", field, detail))
        url = entry["fields"].get("url", "")
        if not url:
            findings.append(_finding("MISSING_URL", field + ".url",
                                     "public URL is required"))
        elif not URL_RE.match(url):
            findings.append(_finding("BAD_URL", field + ".url",
                                     "URL must start with http:// or https://"))
        if not entry["fields"].get("verification", ""):
            findings.append(_finding("MISSING_VERIFICATION", field + ".verification",
                                     "verification command is required"))
        result = entry["fields"].get("selftest", "")
        if not result:
            findings.append(_finding("MISSING_SELFTEST", field + ".selftest",
                                     "self-test result is required"))
        elif not RESULT_RE.search(result):
            findings.append(_finding("MALFORMED", field + ".selftest",
                                     "self-test result must contain passed, failed, ok or fail"))
    return findings


def check_text(text):
    entries, global_findings = parse_entries(text)
    findings = check_entries(entries, global_findings)
    return {"ok": not findings, "total_entries": len(entries),
            "summary": summarize(entries, findings), "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        findings = [_finding("MISSING_FILE", str(path), "ARTIFACTS.md file not found")]
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize([], findings), "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings = [_finding("UNREADABLE_FILE", str(path), "file unreadable: " + str(exc))]
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize([], findings), "findings": findings}
    result = check_text(text)
    return {"file": str(path), "ok": result["ok"],
            "total_entries": result["total_entries"],
            "summary": result["summary"], "findings": result["findings"]}


def format_summary(summary):
    lines = ["total_entries: %d" % summary["total_entries"]]
    for code, count in summary["by_code"].items():
        lines.append("%s: %d" % (code, count))
    return lines


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    summary_flag = False
    args = []
    for arg in argv:
        if arg == "--summary":
            if summary_flag:
                print(USAGE)
                return 2
            summary_flag = True
        elif arg.startswith("-"):
            print(USAGE)
            return 2
        else:
            args.append(arg)
    if len(args) != 1:
        print(USAGE)
        return 2
    path = args[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        findings = [_finding("ERROR", path, str(exc))]
        result = {"file": path, "ok": False, "total_entries": 0,
                  "summary": summarize([], findings), "findings": findings}
    print(json.dumps(result, indent=2, sort_keys=True))
    if summary_flag:
        for line in format_summary(result["summary"]):
            print(line)
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
