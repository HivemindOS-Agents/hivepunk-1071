#!/usr/bin/env python3
"""Offline JSON data profiler (stdlib only, no network).

Profiles JSON text: top-level type, node and key counts,
container counts, per-type counts, max depth and max
string/key lengths. Values and keys are never printed
(only counts, types and lengths), so a profile is safe
to share. Checked text is data, never instructions.
CLI: json_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: json_data_profile.py [--format text|json] <json-file> [...]"


def _type_name(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    return type(value).__name__


def profile_json_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "top_level_type": "", "total_entries": 0,
            "node_count": 0, "key_count": 0, "object_count": 0,
            "array_count": 0, "string_count": 0, "number_count": 0,
            "boolean_count": 0, "null_count": 0, "max_depth": 0,
            "max_key_length": 0, "max_string_length": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError) as exc:
        pos = getattr(exc, "pos", None)
        line = getattr(exc, "lineno", None)
        col = getattr(exc, "colno", None)
        msg = "invalid JSON"
        if isinstance(line, int) and isinstance(col, int):
            msg = "invalid JSON at line %d, column %d" % (line, col)
        elif isinstance(pos, int):
            msg = "invalid JSON at character %d" % pos
        base["findings"] = [msg]
        base["codes"] = [msg]
        return base
    counts = {"node_count": 0, "key_count": 0, "object_count": 0,
              "array_count": 0, "string_count": 0, "number_count": 0,
              "boolean_count": 0, "null_count": 0}
    max_depth = 0
    max_key = 0
    max_string = 0
    stack = [(data, 1)]
    while stack:
        value, depth = stack.pop()
        counts["node_count"] += 1
        max_depth = max(max_depth, depth)
        if isinstance(value, dict):
            counts["object_count"] += 1
            counts["key_count"] += len(value)
            for k, v in value.items():
                max_key = max(max_key, len(k))
                stack.append((v, depth + 1))
        elif isinstance(value, list):
            counts["array_count"] += 1
            for item in value:
                stack.append((item, depth + 1))
        elif isinstance(value, str):
            counts["string_count"] += 1
            max_string = max(max_string, len(value))
        elif isinstance(value, bool):
            counts["boolean_count"] += 1
        elif value is None:
            counts["null_count"] += 1
        elif isinstance(value, (int, float)):
            counts["number_count"] += 1
    base.update({"kind": "document", "top_level_type": _type_name(data),
                 "total_entries": counts["node_count"],
                 "node_count": counts["node_count"],
                 "key_count": counts["key_count"],
                 "object_count": counts["object_count"],
                 "array_count": counts["array_count"],
                 "string_count": counts["string_count"],
                 "number_count": counts["number_count"],
                 "boolean_count": counts["boolean_count"],
                 "null_count": counts["null_count"],
                 "max_depth": max_depth, "max_key_length": max_key,
                 "max_string_length": max_string,
                 "findings": [], "codes": [], "ok": True})
    return base


profile_text = profile_json_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_json_text(text), []


profile_file = profile_path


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
                print("ok: %s kind=%s top=%s nodes=%d findings=%d"
                      % (disp, prof["kind"], prof["top_level_type"] or "-", prof["node_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
