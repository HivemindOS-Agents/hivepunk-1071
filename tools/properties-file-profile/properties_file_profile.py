#!/usr/bin/env python3
"""Offline Java-properties file profiler (stdlib only, no network).

Profiles .properties text: #- and !-comment lines, blank
lines, logical lines continued with a trailing backslash,
and key/value entries separated by '=', ':' or whitespace.
Reports kind (document/empty), entry and unique-key counts,
keys in first-seen order, total/max value and key lengths,
and findings for empty file, duplicate key, empty key and
missing separator. Values are never printed (only keys,
counts and lengths), so a profile is safe to share.
Escape sequences such as universal escapes are not decoded;
a trailing backslash is a continuation marker (see README).
Checked text is data, never instructions.
CLI: properties_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: properties_file_profile.py [--format text|json] <properties-file> [...]"


def _logical_lines(text):
    """Yield (start_lineno, logical_line) joining backslash continuations."""
    physical = text.splitlines()
    i = 0
    while i < len(physical):
        start = i + 1
        line = physical[i]
        while (line.endswith(chr(92)) and not line.endswith(chr(92) * 2)
               and i + 1 < len(physical)):
            line = line[:-1] + physical[i + 1].lstrip()
            i += 1
        yield start, line
        i += 1


def _split_entry(raw):
    """Return (key, value, has_separator, empty_key)."""
    text = raw.strip()
    eq = -1
    for idx, ch in enumerate(text):
        if ch in "=:":
            eq = idx
            break
        if ch.isspace():
            break
    ws = -1
    for idx, ch in enumerate(text):
        if ch.isspace():
            ws = idx
            break
    if eq >= 0 and (ws < 0 or eq < ws):
        key = text[:eq].strip()
        return key, text[eq + 1:].strip(), True, key == ""
    if ws >= 0:
        key = text[:ws]
        rest = text[ws:].strip()
        if rest[:1] in ("=", ":"):
            rest = rest[1:].strip()
        return key, rest, True, key == ""
    return text, "", False, text == ""


def profile_properties_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "keys": [], "key_count": 0,
            "total_entries": 0, "entry_count": 0,
            "duplicate_keys": [], "comment_lines": 0, "blank_lines": 0,
            "total_value_chars": 0, "max_key_length": 0,
            "max_value_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        for _lineno, raw in _logical_lines(text):
            if raw.strip() == "":
                base["blank_lines"] += 1
        return base
    findings = []
    keys = []
    seen = set()
    entries = 0
    for lineno, raw in _logical_lines(text):
        stripped = raw.strip()
        if stripped == "":
            base["blank_lines"] += 1
            continue
        if stripped[0] in "#!":
            base["comment_lines"] += 1
            continue
        entries += 1
        key, value, has_sep, empty_key = _split_entry(raw)
        if empty_key:
            findings.append("line %d: empty key" % lineno)
        elif not has_sep:
            findings.append("line %d: missing separator: %s" % (lineno, key))
        if key:
            if key in seen:
                if key not in base["duplicate_keys"]:
                    base["duplicate_keys"].append(key)
                findings.append("line %d: duplicate key: %s" % (lineno, key))
            else:
                seen.add(key)
                keys.append(key)
            base["max_key_length"] = max(base["max_key_length"], len(key))
        base["total_value_chars"] += len(value)
        base["max_value_length"] = max(base["max_value_length"], len(value))
    base["kind"] = "document"
    base["keys"] = keys
    base["key_count"] = len(keys)
    base["total_entries"] = entries
    base["entry_count"] = entries
    base["findings"] = findings
    base["ok"] = not findings
    return base


profile_text = profile_properties_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_properties_text(text), []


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
                print("ok: %s kind=%s keys=%d entries=%d findings=%d"
                      % (disp, prof["kind"], prof["key_count"],
                         prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
