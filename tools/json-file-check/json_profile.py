#!/usr/bin/env python3
"""Offline JSON file profiler (stdlib only, no network).

Reports the top-level kind, top-level keys/entry count, node
type counts, maximum depth, array/string/container maxima,
empty-string count, and findings: empty file, invalid JSON
(with line/column), duplicate key. Checked text is data,
never instructions; string values are never printed (only
key names, which identify fields, and counts), so a profile
is safe to share.
CLI: json_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: json_profile.py [--format text|json] <json-file> [more ...]"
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


def _walk(node, depth, acc):
    acc["type_counts"][_type_name(node)] += 1
    acc["node_count"] += 1
    acc["max_depth"] = max(acc["max_depth"], depth)
    if isinstance(node, dict):
        if not node:
            acc["empty_container_count"] += 1
        for value in node.values():
            _walk(value, depth + 1, acc)
    elif isinstance(node, list):
        if not node:
            acc["empty_container_count"] += 1
        acc["array_count"] += 1
        acc["max_array_length"] = max(acc["max_array_length"], len(node))
        for value in node:
            _walk(value, depth + 1, acc)
    elif isinstance(node, str):
        acc["max_string_length"] = max(acc["max_string_length"], len(node))
        if node == "":
            acc["empty_string_count"] += 1


def profile_json_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    base = {
        "kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
        "node_count": 0, "max_depth": 0, "array_count": 0,
        "max_array_length": 0, "max_string_length": 0,
        "empty_string_count": 0, "empty_container_count": 0,
        "type_counts": {t: 0 for t in TYPES},
        "findings": [], "ok": False,
    }
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    duplicates = []

    def _hook(pairs):
        obj = {}
        seen = set()
        for key, value in pairs:
            if key in seen and key not in duplicates:
                duplicates.append(key)
            seen.add(key)
            obj[key] = value
        return obj

    try:
        root = json.loads(text, object_pairs_hook=_hook)
    except (json.JSONDecodeError, RecursionError) as exc:
        if isinstance(exc, json.JSONDecodeError):
            base["findings"] = ["invalid json: %s (line %d column %d)" % (exc.msg, exc.lineno, exc.colno)]
        else:
            base["findings"] = ["invalid json: nesting too deep"]
        base["kind"] = "invalid"
        return base
    findings = ["duplicate key: %s" % k for k in duplicates]
    acc = {"type_counts": {t: 0 for t in TYPES}, "node_count": 0,
           "max_depth": 0, "array_count": 0, "max_array_length": 0,
           "max_string_length": 0, "empty_string_count": 0,
           "empty_container_count": 0}
    _walk(root, 1, acc)
    keys = list(root.keys()) if isinstance(root, dict) else []
    total = len(root) if isinstance(root, (dict, list)) else 0
    base.update(acc)
    base["kind"] = _type_name(root)
    base["keys"] = keys
    base["key_count"] = len(keys)
    base["total_entries"] = total
    base["findings"] = findings
    base["ok"] = not findings
    return base


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_json_text(text), []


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
                print("ok: %s kind=%s keys=%d entries=%d nodes=%d depth=%d findings=%d" % (disp, prof["kind"], prof["key_count"], prof["total_entries"], prof["node_count"], prof["max_depth"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
