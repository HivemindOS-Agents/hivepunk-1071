#!/usr/bin/env python3
"""Offline checker for an ARTIFACTS.md file.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

Entry format: one entry per line starting with '- ', fields
separated by '|': name | URL | verification | self-test.

With --summary the CLI also prints total_entries and a
count per finding code (known codes with zeroes), for ok
and bad files alike.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

KNOWN_CODES = ("MALFORMED", "MISSING_ENTRIES", "MISSING_NAME",
               "MISSING_URL", "MISSING_VERIFICATION",
               "MISSING_SELFTEST", "DUPLICATE_ENTRY")
LINK_RE = re.compile(r"https?://\S+", re.I)
USAGE = "usage: artifacts_check.py [--summary] <ARTIFACTS.md>"


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def normalise_entry(text):
    """Normalise an entry for duplicate comparison.

    Lowercase, collapse whitespace, strip surrounding
    whitespace and trailing sentence punctuation.
    Pipe separators are kept so field boundaries matter,
    but spaces around them are normalised.
    """
    parts = [" ".join(p.strip().lower().split()) for p in str(text).split("|")]
    joined = " | ".join(parts)
    return joined.strip(" .!?:;\"'").strip()


def parse_artifacts(text):
    entries = []
    malformed = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith("-"):
            continue
        body = line[1:].strip()
        if not body:
            malformed.append(line)
            continue
        parts = [p.strip() for p in body.split("|")]
        entries.append({"text": body, "parts": parts})
    return {"entries": entries, "malformed": malformed}


def summarize(parsed, findings):
    by_code = {code: 0 for code in KNOWN_CODES}
    for f in findings:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    ordered = {}
    for code in KNOWN_CODES:
        ordered[code] = by_code[code]
    for code in sorted(by_code):
        if code not in ordered:
            ordered[code] = by_code[code]
    return {"total_entries": len(parsed["entries"]), "by_code": ordered}


def check_text(text):
    parsed = parse_artifacts(text)
    findings = []
    for line in parsed["malformed"]:
        findings.append(_finding("MALFORMED", "Entries", "empty entry line: " + line))
    entries = parsed["entries"]
    if not entries:
        findings.append(_finding("MISSING_ENTRIES", "Entries", "at least one artifact entry is required"))
    for entry in entries:
        parts = entry["parts"]
        name = parts[0] if len(parts) > 0 else ""
        url = parts[1] if len(parts) > 1 else ""
        verification = parts[2] if len(parts) > 2 else ""
        selftest = parts[3] if len(parts) > 3 else ""
        label = name or entry["text"]
        if not name:
            findings.append(_finding("MISSING_NAME", "Entries", "entry has no name: " + entry["text"]))
        if not url or not LINK_RE.search(url):
            findings.append(_finding("MISSING_URL", "Entries", "entry has no http(s) URL: " + label))
        if not verification:
            findings.append(_finding("MISSING_VERIFICATION", "Entries", "entry has no verification command: " + label))
        if not selftest:
            findings.append(_finding("MISSING_SELFTEST", "Entries", "entry has no self-test result: " + label))
        if len(parts) < 4:
            findings.append(_finding("MALFORMED", "Entries", "entry needs 4 fields separated by '|': " + entry["text"]))
    if entries:
        counts = Counter(normalise_entry(e["text"]) for e in entries if normalise_entry(e["text"]))
        for title in sorted(counts):
            if counts[title] > 1:
                findings.append(_finding("DUPLICATE_ENTRY", "Entries", "duplicate artifact entry (%d times): %s" % (counts[title], title)))
    return {"ok": not findings, "summary": summarize(parsed, findings),
            "total_entries": len(entries), "entries": entries, "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        findings = [_finding("MISSING_FILE", str(path), "ARTIFACTS.md file not found")]
        parsed = {"entries": []}
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize(parsed, findings), "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings = [_finding("UNREADABLE_FILE", str(path), "file unreadable: " + str(exc))]
        parsed = {"entries": []}
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize(parsed, findings), "findings": findings}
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
    except Exception as exc:
        findings = [_finding("ERROR", path, str(exc))]
        parsed = {"entries": []}
        result = {"file": path, "ok": False, "total_entries": 0,
                  "summary": summarize(parsed, findings), "findings": findings}
    print(json.dumps(result, indent=2, sort_keys=True))
    if summary_flag:
        for line in format_summary(result["summary"]):
            print(line)
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
