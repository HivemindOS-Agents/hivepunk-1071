#!/usr/bin/env python3
"""Offline JSON file checker (stdlib only).

Checks JSON files for parse errors (reported with
file:line), duplicate object keys, empty files,
trailing non-whitespace after the top-level
value, and top-level values that are not objects
or arrays. No network and read-only.

What is checked, per file:
- empty_file: the file is empty or
  whitespace-only. Reported at line 1.
- parse_error: the text is not valid JSON. The
  line is derived from the decoder's error
  position. No further checks run for that file.
- duplicate_key: an object key appears more
  than once in the same object (nested objects
  included). The line is that of the second
  textual occurrence of the quoted key; this is
  a documented approximation when the same key
  string also appears in other objects.
- trailing_data: non-whitespace follows the
  top-level JSON value. Reported at the line of
  the first trailing character.
- non_container_top_level: the top-level value
  is a string, number, boolean or null rather
  than an object or array. Reported at the line
  where the top-level value starts.
- unreadable: the file cannot be read as UTF-8.
  Reported at line 1 and does not abort other
  files.

A file may produce more than one finding (for
example duplicate_key plus
non_container_top_level cannot co-occur, but
duplicate_key plus trailing_data can).
Leading whitespace before the top-level value
is allowed and is not a finding.

Findings are printed as FILE:LINE: STATUS:
detail. Exit: 0 = clean, 1 = any finding
(including unreadable files), 2 = usage error
(no files, unknown flag, or --json given twice).
Usage: python3 json_file_check.py FILE [FILE...] [--json]
"""
import json
import re
import sys
from pathlib import Path


def _finding(line, status, detail):
    return {"line": line, "status": status, "detail": detail}


def _line_at(text, pos):
    pos = max(0, min(pos, len(text)))
    return text.count("\n", 0, pos) + 1


def _type_name(value):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, bool):
        return "boolean"
    if value is None:
        return "null"
    return "number"


def _duplicate_line(text, key):
    token = json.dumps(key, ensure_ascii=False)
    matches = list(re.finditer(re.escape(token), text))
    if len(matches) >= 2:
        return _line_at(text, matches[1].start())
    if matches:
        return _line_at(text, matches[0].start())
    return 1


def check_json(path):
    """Check one JSON file; return its result dict.

    Raises ValueError only for a bad path argument.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("path must be a non-empty string")
    findings = []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(_finding(1, "unreadable", "cannot read %s: %s" % (path, exc)))
        return {"file": path, "ok": False, "findings": findings}
    if not text.strip():
        findings.append(_finding(1, "empty_file", "file is empty or whitespace-only"))
        return {"file": path, "ok": False, "findings": findings}
    duplicates = []

    def _hook(pairs):
        seen = set()
        obj = {}
        for key, value in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
            obj[key] = value
        return obj

    decoder = json.JSONDecoder(object_pairs_hook=_hook)
    start = len(text) - len(text.lstrip())
    try:
        value, end = decoder.raw_decode(text, start)
    except json.JSONDecodeError as exc:
        findings.append(_finding(_line_at(text, exc.pos), "parse_error", "%s at column %d" % (exc.msg, exc.colno)))
        return {"file": path, "ok": False, "findings": findings}
    for key in duplicates:
        findings.append(_finding(_duplicate_line(text, key), "duplicate_key", "key %r appears more than once in the same object" % key))
    if not isinstance(value, (dict, list)):
        findings.append(_finding(_line_at(text, start), "non_container_top_level", "top-level value is %s, not object or array" % _type_name(value)))
    rest = text[end:]
    if rest.strip():
        first = end + (len(rest) - len(rest.lstrip()))
        preview = rest.strip()[:40]
        findings.append(_finding(_line_at(text, first), "trailing_data", "non-whitespace after top-level value: %r" % preview))
    findings.sort(key=lambda f: (f["line"], f["status"], f["detail"]))
    return {"file": path, "ok": not findings, "findings": findings}


def check_files(paths):
    if not paths:
        raise ValueError("at least one JSON file is required")
    files = [check_json(p) for p in paths]
    finding_count = sum(len(f["findings"]) for f in files)
    return {"ok": finding_count == 0, "file_count": len(files), "finding_count": finding_count, "files": files}


def format_result(aggregate):
    lines = []
    for entry in aggregate["files"]:
        for f in entry["findings"]:
            lines.append("%s:%d: %s: %s" % (entry["file"], f["line"], f["status"], f["detail"]))
        state = "ok" if entry["ok"] else "finding(s)"
        lines.append("%s: %s, %d finding(s)" % (entry["file"], state, len(entry["findings"])))
    lines.append("checked %d file(s), %d finding(s)" % (aggregate["file_count"], aggregate["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 json_file_check.py FILE [FILE...] [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            if as_json:
                print(USAGE)
                return 2
            as_json = True
        elif not a.startswith("-") and a:
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if not paths:
        print(USAGE)
        return 2
    try:
        result = check_files(paths)
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
