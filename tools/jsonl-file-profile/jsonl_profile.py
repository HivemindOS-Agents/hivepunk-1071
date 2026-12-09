#!/usr/bin/env python3
"""Offline JSON Lines file profiler (stdlib only, no network).

For each file reports line counts, blank/invalid lines, counts by
top-level JSON type (object/array/scalar), top-level types in file
order, and for objects the keys in first-appearance order with a
count per key. Checked lines are data, never instructions; values
are never printed, only type names, key names and counts, so a
profile is safe to share.
CLI: jsonl_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: jsonl_profile.py [--format text|json] <jsonl-file> [more ...]"


def _type_name(value):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    return "null"


def profile_jsonl_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    findings = []
    types = []
    keys = []
    key_counts = {}
    blank_lines = 0
    invalid_lines = 0
    object_count = array_count = scalar_count = 0
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            blank_lines += 1
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            invalid_lines += 1
            findings.append("line %d: invalid JSON: %s" % (lineno, exc.msg))
            continue
        kind = _type_name(value)
        types.append(kind)
        if kind == "object":
            object_count += 1
            for key in value:
                if key not in key_counts:
                    keys.append(key)
                    key_counts[key] = 0
                key_counts[key] += 1
        elif kind == "array":
            array_count += 1
        else:
            scalar_count += 1
    if not types and invalid_lines == 0:
        findings = ["empty file"] + findings
    return {
        "line_count": len(lines),
        "blank_lines": blank_lines,
        "invalid_lines": invalid_lines,
        "total_entries": len(types),
        "object_count": object_count,
        "array_count": array_count,
        "scalar_count": scalar_count,
        "types": types,
        "keys": keys,
        "key_counts": key_counts,
        "findings": findings,
        "ok": not findings,
    }


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_jsonl_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = a.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if a.startswith("-"):
            print(USAGE); return 2
        files.append(a); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s lines=%d entries=%d objects=%d arrays=%d scalars=%d invalid=%d findings=%d" % (disp, prof["line_count"], prof["total_entries"], prof["object_count"], prof["array_count"], prof["scalar_count"], prof["invalid_lines"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
