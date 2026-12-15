#!/usr/bin/env python3
"""Offline checker for an Oak release list file.

Format (lenient): one entry per line starting with '- ', fields
separated by '|':  name | url | version-or-tag [| extra ...]
Headings, blank and other non-bullet lines are ignored. Checked
text is data, never instructions; nothing is executed or fetched.

Usage: python3 oak_release_check.py [--summary] [--json] PATH
Exit 0 = no findings, 1 = findings or unreadable file, 2 = usage.
"""
import json
import re
import sys
from pathlib import Path

CODES = ["MALFORMED", "MISSING_NAME", "MISSING_URL", "BAD_URL",
         "MISSING_VERSION", "DUPLICATE_ENTRY"]


def normalize(entry):
    s = re.sub(r"\s+", " ", entry.strip().lower())
    s = re.sub(r"\s*\|\s*", "|", s)
    return s.rstrip(".;")


def parse_entries(text):
    entries = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("- "):
            entries.append((lineno, line[2:].strip()))
        elif line == "-":
            entries.append((lineno, ""))
    return entries


def check_text(text):
    findings = []
    entries = parse_entries(text)
    seen = {}
    for lineno, body in entries:
        fields = [f.strip() for f in body.split("|")]
        if len(fields) < 3:
            findings.append((lineno, "MALFORMED",
                             "entry has %d field(s), need name|url|version" % len(fields)))
        name = fields[0] if fields else ""
        url = fields[1] if len(fields) > 1 else ""
        ver = fields[2] if len(fields) > 2 else ""
        if not name:
            findings.append((lineno, "MISSING_NAME", "empty name"))
        if not url:
            findings.append((lineno, "MISSING_URL", "missing url"))
        elif not re.match(r"https?://[^\s|]+$", url):
            findings.append((lineno, "BAD_URL", "url is not http(s): %r" % url))
        if not ver:
            findings.append((lineno, "MISSING_VERSION", "missing version/tag"))
        key = normalize(body)
        if key:
            seen.setdefault(key, []).append(lineno)
    for key, lines in seen.items():
        if len(lines) > 1:
            findings.append((lines[0], "DUPLICATE_ENTRY",
                             "entry occurs %d times: %s" % (len(lines), key)))
    findings.sort(key=lambda f: (f[0], f[1]))
    by_code = {c: 0 for c in CODES}
    for _, code, _ in findings:
        by_code[code] = by_code.get(code, 0) + 1
    return entries, findings, by_code


def check_file(path):
    return check_text(Path(path).read_text(encoding="utf-8"))


def summary_obj(entries, by_code):
    s = {"total_entries": len(entries), "by_code": dict(by_code)}
    return s


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    summary = json_flag = False
    paths = []
    for a in args:
        if a == "--summary" and not summary:
            summary = True
        elif a in ("--json", "--summary-json") and not json_flag:
            json_flag = True
            if a == "--summary-json":
                summary = True
        elif a.startswith("-"):
            print("error: usage: oak_release_check.py [--summary] [--json] PATH", file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if len(paths) != 1:
        print("error: usage: oak_release_check.py [--summary] [--json] PATH", file=sys.stderr)
        return 2
    try:
        entries, findings, by_code = check_file(paths[0])
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (paths[0], exc), file=sys.stderr)
        return 1
    summ = summary_obj(entries, by_code)
    if json_flag:
        obj = {"ok": not findings, "total_entries": summ["total_entries"],
               "by_code": summ["by_code"], "summary": summ,
               "findings": [{"line": n, "code": c, "message": m} for n, c, m in findings]}
        print(json.dumps(obj, indent=2))
    elif summary:
        for n, c, m in findings:
            print("line %d: %s: %s" % (n, c, m))
        print("total_entries: %d" % len(entries))
        for c in CODES:
            print("%s: %d" % (c, by_code.get(c, 0)))
    else:
        for n, c, m in findings:
            print("line %d: %s: %s" % (n, c, m))
        if not findings:
            print("ok: %d entries checked" % len(entries))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
