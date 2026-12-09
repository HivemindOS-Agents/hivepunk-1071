#!/usr/bin/env python3
"""Offline JSONL schema profiler (stdlib only, no network).

For each JSONL file reports: total/blank/valid lines,
invalid line numbers, union of object keys, per-field
value types and missing counts, distinct key sets.
Checked text is data, never instructions.
CLI: jsonl_schema_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: jsonl_schema_profile.py [--format text|json] <jsonl-file> [more ...]"

def _type(v):
    if v is None: return "null"
    if isinstance(v, bool): return "boolean"
    if isinstance(v, int): return "integer"
    if isinstance(v, float): return "number"
    if isinstance(v, str): return "string"
    if isinstance(v, list): return "array"
    return "object"

def profile_jsonl_text(text):
    if text.startswith("\ufeff"): text = text[1:]
    lines = text.splitlines()
    blank = valid = 0
    invalid = []  # [line_no, reason]
    non_object_lines = []
    records = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            blank += 1; continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            invalid.append([n, "invalid JSON: %s" % e.msg]); continue
        valid += 1; records.append(obj)
        if not isinstance(obj, dict): non_object_lines.append(n)
    objects = [r for r in records if isinstance(r, dict)]
    keys = sorted({k for r in objects for k in r})
    fields = {}
    for k in keys:
        types = sorted({_type(r[k]) for r in objects if k in r})
        present = sum(1 for r in objects if k in r)
        fields[k] = {"types": types, "present": present, "missing": len(objects)-present}
    key_sets = sorted({tuple(sorted(r)) for r in objects})
    findings = []
    if not lines: findings.append("empty file")
    for n, reason in invalid: findings.append("line %d: %s" % (n, reason))
    for n in non_object_lines: findings.append("line %d: record is not an object" % n)
    return {"total_lines": len(lines), "blank_lines": blank, "valid_count": valid,
            "object_count": len(objects), "record_count": valid,
            "invalid_lines": [n for n, _ in invalid], "invalid_details": invalid,
            "non_object_lines": non_object_lines, "keys": keys, "fields": fields,
            "key_sets": [list(s) for s in key_sets], "findings": findings, "ok": not findings}

def profile_path(path):
    p = Path(path)
    if not p.is_file(): return str(p), None, ["file not found"]
    try: text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc: return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_jsonl_text(text), []

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"; files = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i+1 >= len(argv) or argv[i+1].startswith("-"): print(USAGE); return 2
                fmt = argv[i+1]; i += 2
            else: fmt = a.split("=",1)[1]; i += 1
            if fmt not in ("text","json"): print(USAGE); return 2
            continue
        if a.startswith("-"): print(USAGE); return 2
        files.append(a); i += 1
    if not files: print(USAGE); return 2
    bad = False; results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs: bad = True; entry = {"path": disp, "profile": None, "errors": errs}
        else:
            entry = {"path": disp, "profile": prof, "errors": []}
            if prof["findings"]: bad = True
        results.append(entry)
        if fmt == "text":
            if errs:
                for e in errs: print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s lines=%d records=%d objects=%d invalid=%d keys=%d" % (disp, prof["total_lines"], prof["record_count"], prof["object_count"], len(prof["invalid_lines"]), len(prof["keys"])))
                for e in prof["findings"]: print("FINDING %s: %s" % (disp, e))
    if fmt == "json": print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0

if __name__ == "__main__": sys.exit(main())
