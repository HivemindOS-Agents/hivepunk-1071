#!/usr/bin/env python3
"""Offline NDJSON (JSON-lines) profiler (stdlib only, no network).

For each file reports: total/blank lines, valid and invalid
lines (with invalid line numbers), object/array/scalar counts,
sorted union of top-level object keys, and per-key frequencies.
Checked text is data, never instructions: values are not printed,
only counts, keys and line numbers.
CLI: ndjson_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from collections import Counter
from pathlib import Path

USAGE = "usage: ndjson_profile.py [--format text|json] <ndjson-file> [more ...]"


def _kind(value):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, bool):
        return "scalar"
    if isinstance(value, (int, float)):
        return "scalar"
    return "scalar"  # str or None


def profile_ndjson_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = 0
    invalid_lines = []
    findings = []
    objects = arrays = scalars = 0
    key_counter = Counter()
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            blank += 1
            continue
        try:
            value = json.loads(line)
        except ValueError:
            invalid_lines.append(n)
            findings.append("line %d: invalid JSON" % n)
            continue
        kind = _kind(value)
        if kind == "object":
            objects += 1
            key_counter.update(value.keys())
        elif kind == "array":
            arrays += 1
        else:
            scalars += 1
    valid = objects + arrays + scalars
    if not lines:
        findings.insert(0, "empty file")
    keys = sorted(key_counter)
    return {
        "total_lines": len(lines),
        "blank_lines": blank,
        "valid_lines": valid,
        "invalid_lines": invalid_lines,
        "entry_count": valid,
        "object_count": objects,
        "array_count": arrays,
        "scalar_count": scalars,
        "keys": keys,
        "key_counts": {k: key_counter[k] for k in keys},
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
    return str(p), profile_ndjson_text(text), []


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
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            entry = {"path": disp, "profile": None, "errors": errs}
        else:
            entry = {"path": disp, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s lines=%d valid=%d objects=%d arrays=%d scalars=%d invalid=%d" % (disp, prof["total_lines"], prof["valid_lines"], prof["object_count"], prof["array_count"], prof["scalar_count"], len(prof["invalid_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
