#!/usr/bin/env python3
"""Offline TOML file profiler (stdlib only, no network).

Reports the top-level keys/entry count, node type counts,
maximum depth, array/string maxima, empty-string/container
counts, and findings: empty file, invalid TOML (with
line/column when reported by the parser). Checked text is
data, never instructions; string values are never printed
(only key names, which identify fields, and counts), so a
profile is safe to share.
CLI: toml_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
Requires Python 3.11+ (tomllib).
"""
import datetime
import re
import sys
import tomllib
from pathlib import Path

USAGE = "usage: toml_profile.py [--format text|json] <toml-file> [more ...]"
TYPES = ("table", "array", "string", "integer", "float", "boolean", "datetime")


def _type_name(node):
    if isinstance(node, bool):
        return "boolean"
    if isinstance(node, dict):
        return "table"
    if isinstance(node, list):
        return "array"
    if isinstance(node, str):
        return "string"
    if isinstance(node, int):
        return "integer"
    if isinstance(node, float):
        return "float"
    return "datetime"


def _is_datetime(node):
    return isinstance(node, (datetime.datetime, datetime.date, datetime.time))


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


def _invalid_finding(exc):
    msg = str(exc).splitlines()[0] if str(exc) else "parse error"
    m = re.search(r"line (\d+).*?column (\d+)", msg)
    if m:
        return "invalid toml: parse error (line %s column %s)" % (m.group(1), m.group(2))
    return "invalid toml: %s" % msg


def profile_toml_text(text):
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
    try:
        root = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        base["findings"] = [_invalid_finding(exc)]
        base["kind"] = "invalid"
        return base
    acc = {"type_counts": {t: 0 for t in TYPES}, "node_count": 0,
           "max_depth": 0, "array_count": 0, "max_array_length": 0,
           "max_string_length": 0, "empty_string_count": 0,
           "empty_container_count": 0}
    _walk(root, 1, acc)
    keys = list(root.keys())
    base.update(acc)
    base["kind"] = "table"
    base["keys"] = keys
    base["key_count"] = len(keys)
    base["total_entries"] = len(keys)
    base["findings"] = []
    base["ok"] = True
    return base


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_toml_text(text), []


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
        import json
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
