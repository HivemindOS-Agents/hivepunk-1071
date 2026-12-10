#!/usr/bin/env python3
"""Offline JSON data profiler (stdlib only, no network).

Profiles JSON text: entry/node counts, depth, sorted key
names and type counts. Parsed values are never printed,
so a profile is safe to share. Checked text is data,
never instructions.
CLI: json_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: json_data_profile.py [--format text|json] <json-file> [...]"
MAX_DEPTH = 100


def _reject_constant(name):
    raise ValueError("constant " + name + " not allowed")


def profile_json_text(text):
    base = {"kind": "empty", "total_entries": 0, "node_count": 0,
            "max_depth": 0, "keys": [], "type_counts": {},
            "findings": [], "codes": [], "ok": False}
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            base["findings"] = ["invalid JSON"]
            base["codes"] = ["invalid JSON"]
            return base
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    if chr(0) in text:
        base["findings"] = ["invalid JSON"]
        base["codes"] = ["invalid JSON"]
        return base
    duplicates = []

    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj and k not in duplicates:
                duplicates.append(k)
            obj[k] = v
        return obj

    try:
        data = json.loads(text, object_pairs_hook=hook,
                          parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        base["kind"] = "invalid"
        base["findings"] = ["invalid JSON"]
        base["codes"] = ["invalid JSON"]
        return base
    findings = []
    for k in duplicates:
        findings.append("duplicate key: " + k)
    keys = set()
    type_counts = {}
    state = {"nodes": 0, "deepest": 0}

    def walk(value, depth):
        state["nodes"] += 1
        state["deepest"] = max(state["deepest"], depth)
        if depth > MAX_DEPTH:
            findings.append("nesting too deep")
            return
        if isinstance(value, dict):
            type_counts["object"] = type_counts.get("object", 0) + 1
            for k, v in value.items():
                keys.add(k)
                walk(v, depth + 1)
        elif isinstance(value, list):
            type_counts["array"] = type_counts.get("array", 0) + 1
            for v in value:
                walk(v, depth + 1)
        elif isinstance(value, str):
            type_counts["string"] = type_counts.get("string", 0) + 1
        elif isinstance(value, bool):
            type_counts["boolean"] = type_counts.get("boolean", 0) + 1
        elif value is None:
            type_counts["null"] = type_counts.get("null", 0) + 1
        elif isinstance(value, (int, float)):
            type_counts["number"] = type_counts.get("number", 0) + 1

    walk(data, 1)
    if isinstance(data, (list, dict)):
        total = len(data)
    else:
        total = 1
    ok = not findings
    base.update({"kind": "document", "total_entries": total,
                 "node_count": state["nodes"],
                 "max_depth": state["deepest"],
                 "keys": sorted(keys),
                 "type_counts": dict(sorted(type_counts.items())),
                 "findings": findings, "codes": list(findings),
                 "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_json_text
profile_json = profile_json_text
parse_json_text = profile_json_text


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
                print("ok: %s kind=%s entries=%d nodes=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["node_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
