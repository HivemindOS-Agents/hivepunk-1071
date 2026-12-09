#!/usr/bin/env python3
"""Offline TOML key profiler (stdlib only, no network).

For each TOML file reports: top-level keys, sorted
dotted leaf paths, per-path value types, table paths,
and findings for empty or invalid TOML.
Checked text is data, never instructions.
CLI: toml_key_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import datetime
import json
import sys
import tomllib
from pathlib import Path

USAGE = "usage: toml_key_profile.py [--format text|json] <toml-file> [more ...]"


def _type(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, int):
        return "integer"
    if isinstance(v, float):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    if isinstance(v, datetime.datetime):
        return "datetime"
    if isinstance(v, datetime.date):
        return "date"
    if isinstance(v, datetime.time):
        return "time"
    return "object"


def _flatten(data, prefix, paths, types, tables):
    for key in data:
        path = "%s.%s" % (prefix, key) if prefix else str(key)
        value = data[key]
        if isinstance(value, dict):
            tables.append(path)
            if value:
                _flatten(value, path, paths, types, tables)
            else:
                paths.append(path)
                types[path] = "object"
        else:
            paths.append(path)
            types[path] = _type(value)


def profile_toml_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        findings.append("invalid TOML: %s" % exc)
        return {"top_level_keys": [], "paths": [], "types": {},
                "tables": [], "key_count": 0, "findings": findings,
                "ok": False}
    paths = []
    types = {}
    tables = []
    _flatten(data, "", paths, types, tables)
    paths.sort()
    tables.sort()
    types = {k: types[k] for k in paths}
    if not text.strip():
        findings.append("empty file")
    elif not paths and not tables:
        findings.append("no keys")
    return {"top_level_keys": sorted(data), "paths": paths,
            "types": types, "tables": tables,
            "key_count": len(paths), "findings": findings,
            "ok": not findings}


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
                print("ok: %s keys=%d top=%d tables=%d" % (disp, prof["key_count"], len(prof["top_level_keys"]), len(prof["tables"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
