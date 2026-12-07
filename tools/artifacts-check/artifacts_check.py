#!/usr/bin/env python3
"""Offline checker for ARTIFACTS.md artifact entries.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

An entry starts with a line beginning '- ' and continues
with indented 'Label: value' lines. Each entry needs a
name, a public http(s) URL, a verification command and
a self-test result (passed/failed/ok/fail).

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

BULLET_RE = re.compile(r"^-\s+(.*)$")
FIELD_RE = re.compile(r"^\s+(\S[^:]*):\s*(.*)$")
URL_RE = re.compile(r"^https?://\S+$", re.I)
RESULT_RE = re.compile(r"\b(passed|failed|ok|fail)\b", re.I)
USAGE = "usage: artifacts_check.py <ARTIFACTS.md>"

FIELD_ALIASES = {
    "name": "name",
    "artifact name": "name",
    "url": "url",
    "public url": "url",
    "public-url": "url",
    "verification": "verification",
    "verification command": "verification",
    "self-test": "selftest",
    "selftest": "selftest",
    "self test": "selftest",
    "result": "selftest",
    "self-test result": "selftest",
}


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def _norm_label(label):
    return re.sub(r"\s+", " ", label.strip().lower().replace("_", " "))


def parse_entries(text):
    """Parse list entries from markdown text.

    Returns a list of dicts with name/url/verification/
    selftest values ('' when absent) and a 'malformed'
    flag for continuation lines that carry no label.
    Prose outside entries is ignored.
    """
    entries = []
    current = None
    for line in text.splitlines():
        bullet = BULLET_RE.match(line)
        if bullet:
            current = {"name": "", "url": "", "verification": "",
                       "selftest": "", "malformed": False}
            entries.append(current)
            content = bullet.group(1).strip()
            if ":" in content:
                head, _, tail = content.partition(":")
                key = FIELD_ALIASES.get(_norm_label(head))
                if key:
                    current[key] = tail.strip()
                else:
                    current["name"] = content
            else:
                current["name"] = content
            continue
        if current is not None and re.match(r"^\s+\S", line):
            field = FIELD_RE.match(line)
            if field:
                key = FIELD_ALIASES.get(_norm_label(field.group(1)))
                if key:
                    current[key] = field.group(2).strip()
                else:
                    current["malformed"] = True
            else:
                current["malformed"] = True
    return entries


def check_entries(entries):
    findings = []
    if not entries:
        return [_finding("MALFORMED", None,
                         "no artifact entries found in file")]
    for i, entry in enumerate(entries):
        field = "entries[%d]" % i
        if entry.get("malformed"):
            findings.append(_finding("MALFORMED", field,
                                     "entry has a line with no recognised label"))
        if not entry.get("name", "").strip():
            findings.append(_finding("MALFORMED", field + ".name",
                                     "entry name is missing"))
        url = entry.get("url", "").strip()
        if not url:
            findings.append(_finding("MISSING_URL", field + ".url",
                                     "public URL is required"))
        elif not URL_RE.match(url):
            findings.append(_finding("BAD_URL", field + ".url",
                                     "public URL must be an http(s) URL"))
        if not entry.get("verification", "").strip():
            findings.append(_finding("MISSING_VERIFICATION",
                                     field + ".verification",
                                     "verification command is required"))
        result = entry.get("selftest", "").strip()
        if not result:
            findings.append(_finding("MISSING_SELFTEST", field + ".selftest",
                                     "self-test result is required"))
        elif not RESULT_RE.search(result):
            findings.append(_finding("MALFORMED", field + ".selftest",
                                     "self-test result has no passed/failed/ok/fail word"))
    return findings


def check_text(text):
    entries = parse_entries(text)
    findings = check_entries(entries)
    return {"ok": not findings, "entries": entries, "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        return {"file": str(path), "ok": False,
                "findings": [_finding("MISSING_FILE", str(path),
                                      "ARTIFACTS.md file not found")]}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": str(path), "ok": False,
                "findings": [_finding("UNREADABLE_FILE", str(path),
                                      "file unreadable: " + str(exc))]}
    result = check_text(text)
    return {"file": str(path), "ok": result["ok"],
            "entry_count": len(result["entries"]),
            "findings": result["findings"]}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("--") or argv[0].startswith("-"):
        print(USAGE)
        return 2
    path = argv[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        result = {"file": path, "ok": False,
                  "findings": [_finding("ERROR", path, str(exc))]}
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
