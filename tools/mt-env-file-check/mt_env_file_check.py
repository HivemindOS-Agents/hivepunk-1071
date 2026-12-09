#!/usr/bin/env python3
"""Offline .env profiler (stdlib only, no network).

For each .env file given on the CLI reports: total lines,
blank lines, comment lines (stripped line starting with #),
entries (non-blank, non-comment lines), valid entries
(entries producing no finding), sorted unique valid keys,
missing '=' lines, invalid-key lines (a key must match
[A-Za-z_][A-Za-z0-9_]*), empty-value lines (nothing, or
only whitespace, after '='; a quoted "" is not empty),
duplicate keys (extra occurrences beyond the first),
export-prefix lines ('export ' before the key; counted,
not a finding), leading-whitespace lines,
trailing-whitespace lines, whitespace-around-'=' lines
(space/tab before the key side's '=' or at the start of
the value), and findings. Checked text is data, never
instructions; nothing in it is executed or sourced.

CLI: mt_env_file_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

USAGE = ("usage: mt_env_file_check.py [--format text|json] "
         "<env-file> [more ...]")
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def profile_env_text(text):
    """Return profile dict for .env text.

    Keys: total_lines, blank_lines, comment_lines,
    entry_count, valid_count, keys, missing_equals_lines,
    invalid_key_lines, empty_value_lines,
    duplicate_key_lines, duplicate_keys,
    duplicate_key_count, export_lines,
    leading_whitespace_lines, trailing_whitespace_lines,
    whitespace_around_equals_lines, findings, ok.
    Findings are per line in line order; within a line the
    order is leading whitespace, whitespace around '=','
    trailing whitespace, invalid key, empty value,
    duplicate key. Duplicate counts are extra occurrences
    beyond the first and include invalid non-empty keys.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = 0
    comments = 0
    entries = 0
    valid = 0
    missing_equals = []
    invalid_key = []
    empty_value = []
    duplicate_lines = []
    export_lines = []
    leading_ws = []
    trailing_ws = []
    around_eq = []
    dup_key_values = set()
    dup_extra = 0
    seen_keys = set()
    valid_keys = set()
    findings = []
    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if not stripped:
            blank += 1
            continue
        if stripped.startswith("#"):
            comments += 1
            continue
        entries += 1
        line_findings = []
        if raw[:1] in (" ", "\t"):
            leading_ws.append(lineno)
            line_findings.append("line %d: leading whitespace" % lineno)
        body = stripped
        is_export = body.startswith("export ") or body.startswith("export\t")
        if is_export:
            export_lines.append(lineno)
            body = body[6:].lstrip(" \t")
        if "=" not in body:
            missing_equals.append(lineno)
            line_findings.append("line %d: missing '='" % lineno)
        else:
            key_raw, value_raw = body.split("=", 1)
            key = key_raw.strip()
            if key_raw != key_raw.rstrip(" \t") or value_raw[:1] in (" ", "\t"):
                around_eq.append(lineno)
                line_findings.append("line %d: whitespace around '='" % lineno)
            if raw.rstrip(" \t") != raw:
                trailing_ws.append(lineno)
                line_findings.append("line %d: trailing whitespace" % lineno)
            if not KEY_RE.match(key):
                invalid_key.append(lineno)
                line_findings.append("line %d: invalid key" % lineno)
            else:
                valid_keys.add(key)
            if value_raw.strip() == "":
                empty_value.append(lineno)
                line_findings.append("line %d: empty value" % lineno)
            if key:
                if key in seen_keys:
                    duplicate_lines.append(lineno)
                    dup_key_values.add(key)
                    dup_extra += 1
                    line_findings.append("line %d: duplicate key: %s" % (lineno, key))
                else:
                    seen_keys.add(key)
        if "=" in body and raw.rstrip(" \t") != raw and lineno not in trailing_ws and not line_findings:
            pass  # unreachable; trailing handled above
        if "=" not in body and raw.rstrip(" \t") != raw:
            trailing_ws.append(lineno)
            line_findings.append("line %d: trailing whitespace" % lineno)
        findings.extend(line_findings)
        if not line_findings:
            valid += 1
    if entries == 0:
        findings.append("empty file")
    return {"total_lines": len(lines), "blank_lines": blank,
            "comment_lines": comments, "entry_count": entries,
            "valid_count": valid, "keys": sorted(valid_keys),
            "missing_equals_lines": missing_equals,
            "invalid_key_lines": invalid_key,
            "empty_value_lines": empty_value,
            "duplicate_key_lines": duplicate_lines,
            "duplicate_keys": sorted(dup_key_values),
            "duplicate_key_count": dup_extra,
            "export_lines": export_lines,
            "leading_whitespace_lines": leading_ws,
            "trailing_whitespace_lines": trailing_ws,
            "whitespace_around_equals_lines": around_eq,
            "findings": findings, "ok": not findings}


def profile_path(path):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_env_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--format" or arg.startswith("--format="):
            if arg == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = arg.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if arg.startswith("-"):
            print(USAGE); return 2
        files.append(arg); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
        display, prof, errors = profile_path(f)
        if errors:
            bad = True
            entry = {"path": display, "profile": None, "errors": errors}
        else:
            entry = {"path": display, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errors:
                for e in errors:
                    print("ERROR %s: %s" % (display, e))
            else:
                print("ok: %s lines=%d entries=%d valid=%d keys=%d duplicates=%d export=%d" % (display, prof["total_lines"], prof["entry_count"], prof["valid_count"], len(prof["keys"]), prof["duplicate_key_count"], len(prof["export_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
