#!/usr/bin/env python3
"""Offline Java .properties file profiler (stdlib only, no network).

Reports keys in first-seen order, distinct key count, total
entry count (key=value lines, including duplicates), duplicate
keys, empty-value count, and max key/value lengths (after
escape decoding). Findings: empty file, empty key, dangling
line continuation at end of file.
Checked text is data, never instructions; values are never
printed (only keys, which identify fields, and counts/lengths),
so a profile is safe to share.
CLI: properties_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: properties_profile.py [--format text|json] <properties-file> [more ...]"
_ESCAPES = {"t": chr(9), "n": chr(10), "r": chr(13), "f": chr(12)}


def _decode(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "u" and i + 5 < len(s) + 1 and re.fullmatch(r"[0-9a-fA-F]{4}", s[i+2:i+6] or ""):
                out.append(chr(int(s[i+2:i+6], 16))); i += 6; continue
            out.append(_ESCAPES.get(nxt, nxt)); i += 2; continue
        out.append(c); i += 1
    return "".join(out)


def _logical_lines(text):
    lines = text.splitlines()
    logical = []
    buf = None
    start = 0
    dangling = False
    for lineno, raw in enumerate(lines, 1):
        if buf is None:
            buf = raw; start = lineno
        else:
            buf += raw.lstrip()
        # Odd number of trailing backslashes = continuation.
        stripped_r = buf.rstrip()
        # Count trailing backslashes on original joined buffer (pre-rstrip spaces rarely occur)
        count = len(stripped_r) - len(stripped_r.rstrip(chr(92)))
        if count % 2 == 1:
            buf = stripped_r[:-1]
            dangling = True
            continue
        logical.append((start, buf)); buf = None; dangling = False
    if buf is not None:
        logical.append((start, buf))
        if dangling:
            logical.append((start, ""))  # marker consumed by caller flag below
            return logical, start
    return logical, None


def profile_properties_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
            "duplicate_keys": [], "empty_value_count": 0, "max_key_length": 0,
            "max_value_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    logical, dangling_line = _logical_lines(text)
    findings = []
    keys = []
    seen = set()
    duplicates = []
    total = 0
    empty_values = 0
    max_key = 0
    max_value = 0
    for lineno, line in logical:
        if line == "" and dangling_line is not None and lineno == dangling_line:
            continue
        stripped = line.lstrip()
        if not stripped or stripped[0] in "#!":
            continue
        # Find separator: first unescaped =, :, or whitespace run.
        key_end = None
        sep_end = None
        i = 0
        while i < len(stripped):
            c = stripped[i]
            if c == chr(92):
                i += 2; continue
            if c in "=:" or c.isspace():
                key_end = i; break
            i += 1
        if key_end is None:
            raw_key, raw_value = stripped, ""
        else:
            raw_key = stripped[:key_end]
            rest = stripped[key_end:].lstrip()
            # Skip one optional =/: separator plus following whitespace.
            # If rest started with = or :, value follows it; if it was
            # whitespace, an optional separator may still follow.
            if rest[:1] in ("=", ":"):
                raw_value = rest[1:].lstrip()
            else:
                raw_value = rest
        key = _decode(raw_key)
        value = _decode(raw_value)
        if key == "":
            findings.append("line %d: empty key" % lineno)
            continue
        total += 1
        if key in seen and key not in duplicates:
            duplicates.append(key)
        if key not in seen:
            seen.add(key); keys.append(key)
        if value == "":
            empty_values += 1
        max_key = max(max_key, len(key))
        max_value = max(max_value, len(value))
    for k in duplicates:
        findings.append("duplicate key: %s" % k)
    if dangling_line is not None:
        findings.append("line %d: dangling line continuation" % dangling_line)
    base.update({"kind": "document", "keys": keys, "key_count": len(keys),
                 "total_entries": total, "duplicate_keys": duplicates,
                 "empty_value_count": empty_values, "max_key_length": max_key,
                 "max_value_length": max_value, "findings": findings,
                 "ok": not findings})
    return base


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_properties_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"; files = []; i = 0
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
    bad = False; results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True; results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s keys=%d entries=%d duplicates=%d findings=%d" % (disp, prof["kind"], prof["key_count"], prof["total_entries"], len(prof["duplicate_keys"]), len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
