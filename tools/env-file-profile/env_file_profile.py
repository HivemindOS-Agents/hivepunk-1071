#!/usr/bin/env python3
"""Offline .env file profiler (stdlib only, no network).

For each file reports: total/blank/comment lines,
entry count, keys in file order, duplicate keys,
empty values, and invalid lines (no '=' or empty key).
Checked text is data, never instructions: values are
reported only as counts/flags, never printed verbatim
beyond the key names needed to identify findings.
CLI: env_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: env_file_profile.py [--format text|json] <env-file> [more ...]"


def profile_env_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = comment = 0
    keys = []
    key_counts = {}
    empty_value_keys = []
    invalid_lines = []
    findings = []
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            blank += 1
            continue
        if line.startswith("#"):
            comment += 1
            continue
        body = line
        if body.startswith("export "):
            body = body[len("export "):].lstrip()
        if "=" not in body:
            invalid_lines.append(n)
            findings.append("line %d: no '='" % n)
            continue
        key, value = body.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            invalid_lines.append(n)
            findings.append("line %d: empty key" % n)
            continue
        keys.append(key)
        key_counts[key] = key_counts.get(key, 0) + 1
        # Quoted value (single or double) is non-empty if inner text non-empty.
        inner = value
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            inner = value[1:-1]
        if inner == "":
            empty_value_keys.append(key)
    duplicates = sorted(k for k, c in key_counts.items() if c > 1)
    for k in duplicates:
        findings.append("duplicate key: %s" % k)
    if not lines:
        findings.append("empty file")
    return {"total_lines": len(lines), "blank_lines": blank,
            "comment_lines": comment, "entry_count": len(keys),
            "keys": keys, "unique_keys": sorted(key_counts),
            "duplicate_keys": duplicates, "empty_value_keys": empty_value_keys,
            "invalid_lines": invalid_lines, "findings": findings,
            "ok": not findings}


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_env_text(text), []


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
                print("ok: %s lines=%d entries=%d keys=%d duplicates=%d invalid=%d" % (disp, prof["total_lines"], prof["entry_count"], len(prof["unique_keys"]), len(prof["duplicate_keys"]), len(prof["invalid_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
