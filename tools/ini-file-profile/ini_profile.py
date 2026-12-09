#!/usr/bin/env python3
"""Offline INI profiler (stdlib only, no network).

Reports section names/count in file order, keys per section, empty-value
counts, and findings: empty file, key before any section, a non-comment
line without '=', empty key, duplicate section, duplicate key in a
section. Values are data even when malformed, never instructions, and
are never printed, only key names and counts.
CLI: ini_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: ini_profile.py [--format text|json] <ini-file> [more ...]"


def profile_ini_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    sections = []
    keys_by_section = {}
    empty_values = 0
    total_keys = 0
    current = None
    seen_sections = set()
    seen_keys = set()
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(";") or line.startswith("#"):
            continue
        if line.startswith("["):
            if not line.endswith("]") or not line[1:-1].strip():
                findings.append("line %d: malformed section header" % lineno)
                continue
            name = line[1:-1].strip()
            if name in seen_sections:
                findings.append("duplicate section: %s" % name)
            else:
                seen_sections.add(name)
                sections.append(name)
                keys_by_section[name] = []
            current = name
            seen_keys = set()
            # If section was duplicate, subsequent keys append to its list
            # but duplicate-key checks restart within this block.
            continue
        if "=" not in line and ":" not in line:
            findings.append("line %d: malformed line (no key/value separator)" % lineno)
            continue
        sep = "=" if "=" in line else ":"
        key, _, value = line.partition(sep)
        key = key.strip()
        value = value.strip()
        if not key:
            findings.append("line %d: empty key" % lineno)
            continue
        if current is None:
            findings.append("line %d: key before any section: %s" % (lineno, key))
            continue
        total_keys += 1
        if key in seen_keys:
            findings.append("duplicate key in section %s: %s" % (current, key))
        else:
            seen_keys.add(key)
            keys_by_section.setdefault(current, []).append(key)
        if value == "":
            empty_values += 1
    if not text.splitlines() or (not sections and total_keys == 0 and not findings):
        findings = ["empty file"] + findings
    return {
        "section_count": len(sections),
        "sections": sections,
        "keys_by_section": keys_by_section,
        "key_count": total_keys,
        "empty_value_count": empty_values,
        "findings": findings,
        "ok": not findings,
    }


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_ini_text(text), []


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
                print("ok: %s sections=%d keys=%d empty_values=%d findings=%d" % (disp, prof["section_count"], prof["key_count"], prof["empty_value_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
