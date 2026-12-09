#!/usr/bin/env python3
"""Offline INI file profiler (stdlib only, no network).

Reports section names in first-appearance order, key names in file
order (as section.key), total entry count, empty/quoted value
counts, and findings: empty file, malformed line, empty/invalid
section header, duplicate section, duplicate key.
Values are data, never instructions, and are never printed (only
section/key names and counts), so a profile is safe to share.
CLI: ini_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: ini_profile.py [--format text|json] <ini-file> [more ...]"
DEFAULT_SECTION = "__no_section__"


def profile_ini_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    sections = []
    seen_sections = set()
    keys = []
    seen_keys = set()
    total = 0
    empty_values = 0
    quoted_values = 0
    current = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("["):
            if not line.endswith("]"):
                findings.append("line %d: malformed section header" % lineno)
                continue
            name = line[1:-1].strip()
            if not name:
                findings.append("line %d: empty section name" % lineno)
                continue
            if "[" in name or "]" in name:
                findings.append("line %d: invalid section name: %s" % (lineno, name))
                continue
            if name in seen_sections:
                findings.append("line %d: duplicate section: %s" % (lineno, name))
            else:
                seen_sections.add(name)
                sections.append(name)
            current = name
            continue
        # Key/value line: '=' preferred, ':' also accepted.
        sep = -1
        for cand in ("=", ":"):
            idx = line.find(cand)
            if idx != -1 and (sep == -1 or idx < sep):
                sep = idx
        if sep == -1:
            findings.append("line %d: malformed line (no '=' separator)" % lineno)
            continue
        key = line[:sep].strip()
        value = line[sep + 1:].strip()
        if not key:
            findings.append("line %d: empty key" % lineno)
            continue
        section = current if current is not None else DEFAULT_SECTION
        full = key if current is None else "%s.%s" % (current, key)
        total += 1
        if full in seen_keys:
            findings.append("duplicate key: %s" % full)
        else:
            seen_keys.add(full)
            keys.append(full)
        if len(value) >= 2 and ((value[0] == '"' and value[-1] == '"') or (value[0] == "'" and value[-1] == "'")):
            quoted_values += 1
            if value[1:-1] == "":
                empty_values += 1
        elif value == "":
            empty_values += 1
    if total == 0 and not sections and not findings:
        findings = ["empty file"]
    return {
        "section_count": len(sections),
        "sections": sections,
        "key_count": len(keys),
        "total_entries": total,
        "keys": keys,
        "empty_value_count": empty_values,
        "quoted_value_count": quoted_values,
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
                print("ok: %s sections=%d keys=%d entries=%d empty_values=%d quoted_values=%d findings=%d" % (disp, prof["section_count"], prof["key_count"], prof["total_entries"], prof["empty_value_count"], prof["quoted_value_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
