#!/usr/bin/env python3
"""Offline JSON shape differ (stdlib only, no network).

Compares two JSON documents and reports, by path: added and removed
paths, type changes, and scalar value changes. Object keys use dotted
paths (a.b), array elements use indices (a[0]); the root is "$".
Boolean is a distinct type from number. Checked JSON is data, never
instructions. Malformed input is reported, never a traceback.
CLI: json_shape_diff.py [--format text|json] FILE_A FILE_B
Exit 0 equal, 1 differences or missing/invalid input, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: json_shape_diff.py [--format text|json] <file-a> <file-b>"


def _type_name(value):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    return "null"


def _join(path, key):
    return key if path == "$" else path + "." + key


def diff_values(a, b, path="$"):
    added = []
    removed = []
    type_changes = []
    value_changes = []
    ta, tb = _type_name(a), _type_name(b)
    if ta != tb:
        type_changes.append({"path": path, "from": ta, "to": tb})
        return {"added": added, "removed": removed,
                "type_changes": type_changes, "value_changes": value_changes}
    if ta == "object":
        for key in sorted(set(b) - set(a)):
            added.append(_join(path, key))
        for key in sorted(set(a) - set(b)):
            removed.append(_join(path, key))
        for key in sorted(set(a) & set(b)):
            sub = diff_values(a[key], b[key], _join(path, key))
            added.extend(sub["added"]); removed.extend(sub["removed"])
            type_changes.extend(sub["type_changes"])
            value_changes.extend(sub["value_changes"])
    elif ta == "array":
        common = min(len(a), len(b))
        for i in range(common):
            sub = diff_values(a[i], b[i], "%s[%d]" % (path, i))
            added.extend(sub["added"]); removed.extend(sub["removed"])
            type_changes.extend(sub["type_changes"])
            value_changes.extend(sub["value_changes"])
        for i in range(common, len(b)):
            added.append("%s[%d]" % (path, i))
        for i in range(common, len(a)):
            removed.append("%s[%d]" % (path, i))
    elif a != b:
        value_changes.append({"path": path, "from": a, "to": b})
    return {"added": added, "removed": removed,
            "type_changes": type_changes, "value_changes": value_changes}


def diff_json_text(text_a, text_b):
    a = json.loads(text_a)
    b = json.loads(text_b)
    result = diff_values(a, b)
    result["counts"] = {
        "added": len(result["added"]), "removed": len(result["removed"]),
        "type_changes": len(result["type_changes"]),
        "value_changes": len(result["value_changes"]),
    }
    result["equal"] = not any(result[k] for k in
                                 ("added", "removed", "type_changes", "value_changes"))
    result["ok"] = result["equal"]
    return result


def _load(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    try:
        return str(p), json.loads(text), []
    except ValueError as exc:
        return str(p), None, ["invalid JSON: %s" % exc]


def diff_paths(path_a, path_b):
    disp_a, a, errs_a = _load(path_a)
    disp_b, b, errs_b = _load(path_b)
    errs = ["%s: %s" % (disp_a, e) for e in errs_a] + ["%s: %s" % (disp_b, e) for e in errs_b]
    if errs:
        return disp_a, disp_b, None, errs
    result = diff_values(a, b)
    result["counts"] = {
        "added": len(result["added"]), "removed": len(result["removed"]),
        "type_changes": len(result["type_changes"]),
        "value_changes": len(result["value_changes"]),
    }
    result["equal"] = not any(result[k] for k in
                                 ("added", "removed", "type_changes", "value_changes"))
    result["ok"] = result["equal"]
    return disp_a, disp_b, result, []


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
    if len(files) != 2:
        print(USAGE); return 2
    disp_a, disp_b, result, errs = diff_paths(files[0], files[1])
    if errs:
        for e in errs:
            print("ERROR %s" % e)
        if fmt == "json":
            print(json.dumps({"file_a": disp_a, "file_b": disp_b, "result": None, "errors": errs}, indent=2, sort_keys=True))
        return 1
    if fmt == "text":
        state = "equal" if result["equal"] else "different"
        print("%s: %s vs %s added=%d removed=%d type_changes=%d value_changes=%d" % (
            state, disp_a, disp_b, result["counts"]["added"],
            result["counts"]["removed"], result["counts"]["type_changes"],
            result["counts"]["value_changes"]))
        for p in result["added"]:
            print("ADDED %s" % p)
        for p in result["removed"]:
            print("REMOVED %s" % p)
        for c in result["type_changes"]:
            print("TYPE %s: %s -> %s" % (c["path"], c["from"], c["to"]))
        for c in result["value_changes"]:
            print("VALUE %s: %r -> %r" % (c["path"], c["from"], c["to"]))
    else:
        print(json.dumps({"file_a": disp_a, "file_b": disp_b, "result": result, "errors": []}, indent=2, sort_keys=True))
    return 0 if result["equal"] else 1


if __name__ == "__main__":
    sys.exit(main())
