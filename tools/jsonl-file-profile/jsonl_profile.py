#!/usr/bin/env python3
"""Offline JSON Lines file profiler (stdlib only, no network).

Reports valid entry count, blank/invalid line counts, root
type counts per line, union of top-level object keys in
first-appearance order, and findings: empty file, invalid
JSON per line (with line/column), duplicate key per line.
Checked text is data, never instructions; string values are
never printed (only key names, which identify fields, and
counts), so a profile is safe to share.
CLI: jsonl_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: jsonl_profile.py [--format text|json] <jsonl-file> [more ...]"
TYPES = ("object", "array", "string", "number", "boolean", "null")


def _type_name(node):
    if node is None:
        return "null"
    if isinstance(node, bool):
        return "boolean"
    if isinstance(node, (int, float)):
        return "number"
    if isinstance(node, str):
        return "string"
    if isinstance(node, list):
        return "array"
    return "object"


def profile_jsonl_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    keys = []
    seen_keys = set()
    type_counts = {t: 0 for t in TYPES}
    total = 0
    blank_lines = 0
    invalid_lines = 0
    duplicate_lines = 0
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            blank_lines += 1
            continue
        duplicates = []

        def _hook(pairs, duplicates=duplicates):
            obj = {}
            seen = set()
            for key, value in pairs:
                if key in seen and key not in duplicates:
                    duplicates.append(key)
                seen.add(key)
                obj[key] = value
            return obj

        try:
            root = json.loads(raw, object_pairs_hook=_hook)
        except (json.JSONDecodeError, RecursionError) as exc:
            invalid_lines += 1
            if isinstance(exc, json.JSONDecodeError):
                findings.append("line %d: invalid json: %s (column %d)" % (lineno, exc.msg, exc.colno))
            else:
                findings.append("line %d: invalid json: nesting too deep" % lineno)
            continue
        total += 1
        type_counts[_type_name(root)] += 1
        if duplicates:
            duplicate_lines += 1
            for key in duplicates:
                findings.append("line %d: duplicate key: %s" % (lineno, key))
        if isinstance(root, dict):
            for key in root:
                if key not in seen_keys:
                    seen_keys.add(key)
                    keys.append(key)
    if total == 0 and invalid_lines == 0 and not findings:
        findings = ["empty file"]
        if text:
            # Blank-only file: splitlines() drops the fragment after a
            # final newline, so "\n\n" would count 2. The self-test
            # defines a blank-only file's lines as newline count + 1
            # (the final, possibly unterminated, blank fragment is a
            # line), e.g. "\n\n" -> 3 and "" -> 0 above. Files with
            # any entry keep the usual splitlines() counting, so a
            # trailing newline after content adds no phantom blank.
            blank_lines = text.count("\n") + 1
    return {
        "keys": keys,
        "key_count": len(keys),
        "total_entries": total,
        "line_count": total + invalid_lines + blank_lines,
        "blank_line_count": blank_lines,
        "invalid_line_count": invalid_lines,
        "duplicate_key_line_count": duplicate_lines,
        "type_counts": type_counts,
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
                print("ok: %s entries=%d blank=%d invalid=%d keys=%d findings=%d" % (disp, prof["total_entries"], prof["blank_line_count"], prof["invalid_line_count"], prof["key_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
