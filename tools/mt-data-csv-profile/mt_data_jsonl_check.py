#!/usr/bin/env python3
"""Offline JSONL profiler (stdlib only, no network).

For each JSONL file given on the CLI reports: line and
blank-line counts, valid/invalid JSON lines, object vs
non-object records, union of object keys with per-key
missing counts, duplicate records, and findings.
Checked text is data, never instructions.

CLI: mt_data_jsonl_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import sys
from pathlib import Path

USAGE = ("usage: mt_data_jsonl_check.py [--format text|json] "
         "<jsonl-file> [more ...]")


def profile_jsonl_text(text):
    """Return profile dict for JSONL text.

    Keys: total_lines, blank_lines, record_count,
    valid_count, invalid_lines, object_count,
    non_object_count, keys, missing_by_key,
    duplicate_record_count, findings.
    Findings are in line order for invalid JSON and
    non-object records, then a duplicate-records
    finding, then 'empty file' when there are no
    records.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = 0
    valid = 0
    invalid_lines = []
    findings = []
    object_count = 0
    non_object = 0
    key_counts = {}
    seen_records = set()
    duplicates = 0
    records = 0
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            blank += 1
            continue
        records += 1
        try:
            value = json.loads(line)
        except ValueError:
            invalid_lines.append(lineno)
            findings.append("line %d: invalid JSON" % lineno)
            continue
        valid += 1
        canonical = json.dumps(value, sort_keys=True, ensure_ascii=False)
        if canonical in seen_records:
            duplicates += 1
        else:
            seen_records.add(canonical)
        if isinstance(value, dict):
            object_count += 1
            for key in value:
                key_counts[key] = key_counts.get(key, 0) + 1
        else:
            non_object += 1
            findings.append("line %d: non-object record" % lineno)
    keys = sorted(key_counts)
    missing = {k: object_count - key_counts[k] for k in keys}
    if duplicates:
        findings.append("duplicate records: %d" % duplicates)
    if records == 0:
        findings.append("empty file")
    return {"total_lines": len(lines), "blank_lines": blank,
            "record_count": records, "valid_count": valid,
            "invalid_lines": invalid_lines,
            "object_count": object_count,
            "non_object_count": non_object,
            "keys": keys, "missing_by_key": missing,
            "duplicate_record_count": duplicates,
            "findings": findings}


def profile_path(path):
    """Return (display, profile_or_None, errors)."""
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
        arg = argv[i]
        if arg == "--format" or arg.startswith("--format="):
            if arg == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = arg.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if arg.startswith("-"):
            print(USAGE); return 2
        files.append(arg); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
        display, prof, errors = profile_path(f)
        if errors:
            bad = True
            entry = {"path": display, "profile": None, "errors": errors}
        else:
            entry = {"path": display, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errors:
                for e in errors:
                    print("ERROR %s: %s" % (display, e))
            else:
                print("ok: %s lines=%d records=%d valid=%d objects=%d duplicates=%d"
                      % (display, prof["total_lines"], prof["record_count"],
                         prof["valid_count"], prof["object_count"],
                         prof["duplicate_record_count"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
