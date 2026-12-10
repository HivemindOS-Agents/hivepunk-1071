#!/usr/bin/env python3
"""Offline plist data profiler (stdlib only, no network).

Profiles Apple plist data: node, key and string counts,
max depth and lengths, and value-type counts. Keys and
values are never printed, so a profile is safe to share.
Checked text is data, never instructions.
CLI: plist_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import plistlib
import sys
from datetime import date, datetime
from pathlib import Path

USAGE = "usage: plist_data_profile.py [--format text|json] <plist-file> [...]"


def _typename(value):
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, dict):
        return "dict"
    if isinstance(value, list):
        return "list"
    if isinstance(value, str):
        return "str"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, (bytes, bytearray)):
        return "data"
    if isinstance(value, (datetime, date)):
        return "date"
    return "other"


def _walk(value, depth, stats):
    stats["node_count"] += 1
    stats["max_depth"] = max(stats["max_depth"], depth)
    stats["type_counts"][_typename(value)] = stats["type_counts"].get(_typename(value), 0) + 1
    if isinstance(value, dict):
        for key, child in value.items():
            name = key if isinstance(key, str) else str(key)
            stats["key_count"] += 1
            stats["max_key_length"] = max(stats["max_key_length"], len(name))
            _walk(child, depth + 1, stats)
    elif isinstance(value, list):
        for child in value:
            _walk(child, depth + 1, stats)
    elif isinstance(value, str):
        stats["max_string_length"] = max(stats["max_string_length"], len(value))


def profile_plist_bytes(data):
    base = {"kind": "empty", "total_entries": 0, "node_count": 0,
            "key_count": 0, "max_depth": 0, "max_string_length": 0,
            "max_key_length": 0, "type_counts": {},
            "findings": [], "codes": [], "ok": False}
    if isinstance(data, str):
        data = data.encode("utf-8")
    if not data or not data.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    # Binary plists (bplist00 header) legitimately contain NUL bytes;
    # reject NUL only in text/XML input, e.g. NUL garbage.
    if b"\x00" in data and not data.startswith(b"bplist"):
        base["findings"] = ["invalid plist"]
        base["codes"] = ["invalid plist"]
        return base
    try:
        value = plistlib.loads(data)
    except (plistlib.InvalidFileException, ValueError, OverflowError, Exception):
        base["findings"] = ["invalid plist"]
        base["codes"] = ["invalid plist"]
        return base
    stats = {"node_count": 0, "max_depth": 0, "key_count": 0,
             "max_string_length": 0, "max_key_length": 0, "type_counts": {}}
    _walk(value, 1, stats)
    base.update({"kind": "document", "total_entries": stats["node_count"],
                 "node_count": stats["node_count"], "key_count": stats["key_count"],
                 "max_depth": stats["max_depth"],
                 "max_string_length": stats["max_string_length"],
                 "max_key_length": stats["max_key_length"],
                 "type_counts": dict(sorted(stats["type_counts"].items())),
                 "findings": [], "codes": [], "ok": True})
    return base


profile_plist_text = profile_plist_bytes
profile_text = profile_plist_bytes


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        data = p.read_bytes()
    except OSError as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_plist_bytes(data), []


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
                print("ok: %s kind=%s nodes=%d keys=%d findings=%d" % (disp, prof["kind"], prof["node_count"], prof["key_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
