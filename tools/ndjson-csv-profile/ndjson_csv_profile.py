#!/usr/bin/env python3
"""Offline NDJSON/JSONL profiler (stdlib only, no network).

Reads a JSON Lines file (one JSON value per line) and reports
per-field type counts, top-level record types, blank/invalid
line numbers, duplicate top-level keys, and max nesting depth.
Values are never printed, so a profile is safe to share.
Checked text is data, never instructions.
CLI: ndjson_csv_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: ndjson_csv_profile.py [--format text|json] <ndjson-file> [...]"
MAX_DEPTH = 100


def _reject_constant(name):
    raise ValueError("constant " + name + " not allowed")


def _type_name(value):
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if value is None:
        return "null"
    if isinstance(value, (int, float)):
        return "number"
    return "unknown"


def _depth(value):
    # Scalar 0; empty container 1; container 1 + deepest child.
    if isinstance(value, dict):
        if not value:
            return 1
        return 1 + max(_depth(v) for v in value.values())
    if isinstance(value, list):
        if not value:
            return 1
        return 1 + max(_depth(v) for v in value)
    return 0


def profile_ndjson_text(text):
    base = {
        "kind": "empty",
        "line_count": 0,
        "record_count": 0,
        "blank_lines": [],
        "invalid_lines": [],
        "duplicate_keys": [],
        "max_depth": 0,
        "record_types": {},
        "fields": {},
        "findings": [],
        "codes": [],
        "ok": False,
    }
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            base["kind"] = "invalid"
            base["findings"] = ["invalid encoding"]
            base["codes"] = ["invalid encoding"]
            return base
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    lines = text.splitlines()
    base["line_count"] = len(lines)
    if not lines:
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    base["kind"] = "document"
    findings = []
    fields = {}
    record_types = {}
    max_depth = 0
    too_deep = False
    for lineno, line in enumerate(lines, start=1):
        if not line.strip():
            base["blank_lines"].append(lineno)
            findings.append("blank line: %d" % lineno)
            continue
        if chr(0) in line:
            base["invalid_lines"].append(lineno)
            findings.append("invalid line: %d" % lineno)
            continue
        hook_dups = []

        def hook(pairs, hook_dups=hook_dups):
            obj = {}
            seen = set()
            dups = set()
            for k, v in pairs:
                if k in seen:
                    dups.add(k)
                seen.add(k)
                obj[k] = v
            hook_dups.append(sorted(dups))
            return obj

        try:
            value = json.loads(line, object_pairs_hook=hook,
                               parse_constant=_reject_constant)
        except (ValueError, RecursionError):
            base["invalid_lines"].append(lineno)
            findings.append("invalid line: %d" % lineno)
            continue
        base["record_count"] += 1
        rtype = _type_name(value)
        record_types[rtype] = record_types.get(rtype, 0) + 1
        d = _depth(value)
        if d > MAX_DEPTH:
            too_deep = True
            d = MAX_DEPTH
        max_depth = max(max_depth, d)
        if isinstance(value, dict):
            # The top-level object is completed last by the parser,
            # so its duplicate set is the last hook entry.
            top_dups = hook_dups[-1] if hook_dups else []
            if top_dups:
                base["duplicate_keys"].append(
                    {"line": lineno, "keys": list(top_dups)})
                findings.append("duplicate top-level keys line %d: %s"
                                % (lineno, ",".join(top_dups)))
            for k in sorted(value):
                entry = fields.setdefault(k, {"count": 0, "types": {}})
                entry["count"] += 1
                t = _type_name(value[k])
                entry["types"][t] = entry["types"].get(t, 0) + 1
    if too_deep:
        findings.append("nesting too deep")
    base["max_depth"] = max_depth
    base["record_types"] = dict(sorted(record_types.items()))
    base["fields"] = {
        k: {"count": v["count"],
            "types": dict(sorted(v["types"].items()))}
        for k, v in sorted(fields.items())}
    base["findings"] = findings
    base["codes"] = list(findings)
    base["ok"] = not findings
    return base


profile_text = profile_ndjson_text
profile_jsonl_text = profile_ndjson_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_ndjson_text(text), []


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
                print("ok: %s lines=%d records=%d max_depth=%d findings=%d"
                      % (disp, prof["line_count"], prof["record_count"],
                         prof["max_depth"], len(prof["findings"])))
                for name in sorted(prof["fields"]):
                    info = prof["fields"][name]
                    types = ",".join("%s=%d" % (t, c)
                                      for t, c in sorted(info["types"].items()))
                    print("field %s: count=%d types=%s" % (name, info["count"], types))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
