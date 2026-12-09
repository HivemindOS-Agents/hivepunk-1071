#!/usr/bin/env python3
"""Offline JSON file profiler (stdlib only, no network).

Reports top-level value type, node count, object/array/string/
number/boolean/null counts, distinct keys in first-seen order,
duplicate keys, max nesting depth, and max key/string-value
lengths. Findings: empty file, invalid JSON (parser message),
duplicate key. String values are never printed (only keys,
which identify fields, and counts/lengths), so a profile is
safe to share. Duplicate keys are detected while parsing;
the last value wins for counting, as in json.loads.
CLI: json_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: json_file_profile.py [--format text|json] <json-file> [...]"


def _type_name(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, dict):
        return "object"
    if isinstance(v, list):
        return "array"
    if isinstance(v, str):
        return "string"
    if isinstance(v, (int, float)):
        return "number"
    return "null"


def profile_json_text(text):
    base = {"kind": "empty", "value_type": None, "total_entries": 0,
            "node_count": 0, "object_count": 0, "array_count": 0,
            "string_count": 0, "number_count": 0, "boolean_count": 0,
            "null_count": 0, "keys": [], "key_count": 0,
            "duplicate_keys": [], "max_depth": 0, "max_key_length": 0,
            "max_string_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    duplicates = []

    def hook(pairs):
        obj = {}
        seen = set()
        for k, v in pairs:
            if k in seen and k not in duplicates:
                duplicates.append(k)
            seen.add(k)
            obj[k] = v
        return obj

    try:
        data = json.loads(text, object_pairs_hook=hook)
    except (json.JSONDecodeError, RecursionError) as exc:
        base["kind"] = "invalid"
        base["findings"] = ["invalid json: %s" % exc]
        return base
    counts = {"object": 0, "array": 0, "string": 0, "number": 0,
              "boolean": 0, "null": 0}
    keys = []
    seen_keys = set()
    state = {"nodes": 0, "max_depth": 0, "max_key": 0, "max_str": 0}

    def walk(v, depth):
        state["nodes"] += 1
        state["max_depth"] = max(state["max_depth"], depth)
        counts[_type_name(v)] += 1
        if isinstance(v, dict):
            for k, child in v.items():
                if k not in seen_keys:
                    seen_keys.add(k)
                    keys.append(k)
                state["max_key"] = max(state["max_key"], len(k))
                walk(child, depth + 1)
        elif isinstance(v, list):
            for item in v:
                walk(item, depth + 1)
        elif isinstance(v, str):
            state["max_str"] = max(state["max_str"], len(v))

    try:
        walk(data, 1)
    except RecursionError as exc:
        base["kind"] = "invalid"
        base["findings"] = ["invalid json: %s" % exc]
        return base
    findings = ["duplicate key: %s" % k for k in duplicates]
    base.update({"kind": "document", "value_type": _type_name(data),
                 "total_entries": state["nodes"] - 1,
                 "node_count": state["nodes"],
                 "object_count": counts["object"],
                 "array_count": counts["array"],
                 "string_count": counts["string"],
                 "number_count": counts["number"],
                 "boolean_count": counts["boolean"],
                 "null_count": counts["null"], "keys": keys,
                 "key_count": len(keys), "duplicate_keys": duplicates,
                 "max_depth": state["max_depth"],
                 "max_key_length": state["max_key"],
                 "max_string_length": state["max_str"],
                 "findings": findings, "ok": not findings})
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
                print("ok: %s kind=%s type=%s nodes=%d entries=%d keys=%d findings=%d" % (disp, prof["kind"], prof["value_type"], prof["node_count"], prof["total_entries"], prof["key_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
