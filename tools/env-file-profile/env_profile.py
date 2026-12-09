#!/usr/bin/env python3
"""Offline .env file profiler (stdlib only, no network).

Reports keys in first-seen order, distinct key count, total
entry count (KEY=value lines, including duplicates),
duplicate/invalid keys, empty-value count, and max key/value
lengths (value after quote removal and, for double quotes,
common escape decoding). Findings: empty file, malformed
line (no '='), empty key, invalid key, duplicate key,
unterminated quoted value.
Checked text is data, never instructions; values are never
printed (only keys, which identify fields, and counts/lengths),
so a profile is safe to share.
Handles blank lines, '#' comment lines, optional 'export '
prefix, single/double-quoted values, inline comments after
unquoted values, and a UTF-8 BOM.
CLI: env_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: env_profile.py [--format text|json] <env-file> [...]"
_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ESCAPES = {"n": chr(10), "t": chr(9), "r": chr(13), "\\": chr(92), '"': '"'}


def _decode_double(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == chr(92) and i + 1 < len(s):
            out.append(_ESCAPES.get(s[i + 1], s[i + 1]))
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def profile_env_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
            "duplicate_keys": [], "invalid_keys": [], "empty_value_count": 0,
            "max_key_length": 0, "max_value_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    findings = []
    keys = []
    seen = set()
    duplicates = []
    invalid = []
    total = 0
    empty_values = 0
    max_key = 0
    max_value = 0
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export ") or line.startswith("export" + chr(9)):
            line = line[6:].lstrip()
        if "=" not in line:
            findings.append("line %d: malformed line (no '=')" % lineno)
            continue
        raw_key, _, raw_value = line.partition("=")
        key = raw_key.strip()
        if key == "":
            findings.append("line %d: empty key" % lineno)
            continue
        value = raw_value.strip()
        unterminated = False
        if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
            value = _decode_double(value[1:-1])
        elif len(value) >= 2 and value[0] == "'" and value[-1] == "'":
            value = value[1:-1]
        elif value[:1] in ('"', "'"):
            unterminated = True
            q = value[0]
            value = value[1:]
            if q == '"':
                value = _decode_double(value)
        else:
            # Inline comment in unquoted value: whitespace + '#'.
            for idx in range(len(value) - 1):
                if value[idx].isspace() and value[idx + 1] == "#":
                    value = value[:idx].rstrip()
                    break
        total += 1
        if not _KEY_RE.match(key):
            invalid.append(key)
            findings.append("line %d: invalid key: %s" % (lineno, key))
        if key in seen and key not in duplicates:
            duplicates.append(key)
        if key not in seen:
            seen.add(key)
            keys.append(key)
        if unterminated:
            findings.append("line %d: unterminated quoted value" % lineno)
        if value == "":
            empty_values += 1
        max_key = max(max_key, len(key))
        max_value = max(max_value, len(value))
    for k in duplicates:
        findings.append("duplicate key: %s" % k)
    base.update({"kind": "document", "keys": keys, "key_count": len(keys),
                 "total_entries": total, "duplicate_keys": duplicates,
                 "invalid_keys": invalid, "empty_value_count": empty_values,
                 "max_key_length": max_key, "max_value_length": max_value,
                 "findings": findings, "ok": not findings})
    return base


def profile_path(path):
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
