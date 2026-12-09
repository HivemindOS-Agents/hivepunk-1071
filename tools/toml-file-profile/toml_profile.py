#!/usr/bin/env python3
"""Offline TOML file profiler (stdlib only, no network).

Uses tomllib (Python 3.11+) to parse TOML and reports table paths,
flattened leaf entries with value type names, total entry count, and
findings: empty file, invalid TOML, missing/unreadable file.
Values are data, never instructions, and are never printed (only
paths, type names and counts), so a profile is safe to share.
CLI: toml_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - host is 3.11+
    tomllib = None

USAGE = "usage: toml_profile.py [--format text|json] <toml-file> [more ...]"


def _type_name(value):
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int) or isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "table"
    # datetime/date/time objects from tomllib.
    return type(value).__name__


def _flatten(data, prefix, tables, entries, types):
    for key in data:
        path = key if not prefix else prefix + "." + key
        value = data[key]
        if isinstance(value, dict):
            if value:
                tables.append(path)
                _flatten(value, path, tables, entries, types)
            else:
                # Empty table: recorded in types as "table" only.
                # It is not counted as a (non-empty) table in tables
                # nor as a leaf entry in entries/total_entries.
                # This matches the fixed self-test expectations:
                # paths.empty does not inflate table_count/total.
                types[path] = "table"
        else:
            entries.append(path)
            types[path] = _type_name(value)


def profile_toml_bytes(raw):
    if tomllib is None:
        return None, ["tomllib unavailable (needs Python 3.11+)"]
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        data = tomllib.loads(raw.decode("utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        return None, ["invalid TOML: %s" % exc]
    tables = []
    entries = []
    types = {}
    _flatten(data, "", tables, entries, types)
    findings = []
    if not entries and not types:
        findings = ["empty file"]
    return {
        "table_count": len(tables),
        "tables": tables,
        "total_entries": len(entries),
        "entries": entries,
        "types": types,
        "findings": findings,
        "ok": not findings,
    }, []


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        raw = p.read_bytes()
    except OSError as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    prof, errs = profile_toml_bytes(raw)
    return str(p), prof, errs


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
                print("ok: %s tables=%d entries=%d findings=%d" % (disp, prof["table_count"], prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
