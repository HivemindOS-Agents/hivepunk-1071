#!/usr/bin/env python3
"""Offline INI file profiler (stdlib only, no network).

Profiles INI text: explicit [section] headers, key=value (or
key: value) entries, comments (; or # full-line) and blank lines.
Reports kind (document/empty), distinct section names in
first-seen order and section_count, entry_count/total_entries,
distinct keys in first-seen order and key_count, duplicate keys
(per section), duplicate section headers, and max key/value/
section lengths. Values are never printed (only keys, counts
and lengths), so a profile is safe to share.

Counting rule fixed here: only explicit [section] headers count
as sections. Entries before the first header belong to the
implicit default area and do not create a section, and a
sectionless file is still kind=document when it has content.
Findings: empty file, malformed line, empty key, empty section
name, malformed section header, duplicate key in a section.
Checked text is data, never instructions.
CLI: ini_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import re
import sys
from pathlib import Path

USAGE = "usage: ini_file_profile.py [--format text|json] <ini-file> [...]"
_SECTION_RE = re.compile(r"^\[([^\]]*)\]\s*(?:[;#].*)?$")


def profile_ini_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    base = {"kind": "empty", "section_count": 0, "sections": [],
            "duplicate_sections": [], "entry_count": 0,
            "total_entries": 0, "default_entries": 0,
            "section_header_count": 0, "keys": [], "key_count": 0,
            "duplicate_keys": [], "entries_by_section": {},
            "max_section_length": 0, "max_key_length": 0,
            "max_value_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    base["kind"] = "document"
    findings = []
    sections = []
    keys = []
    seen_pairs = set()
    current_section = None  # None = implicit default area, not a section
    entries_by_section = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if not stripped or stripped.startswith(";") or stripped.startswith("#"):
            continue
        if stripped.startswith("["):
            m = _SECTION_RE.match(stripped)
            if not m:
                findings.append("line %d: malformed section header" % lineno)
                continue
            name = m.group(1).strip()
            if not name:
                findings.append("line %d: empty section name" % lineno)
                continue
            base["section_header_count"] += 1
            current_section = name
            if name not in sections:
                sections.append(name)
            elif name not in base["duplicate_sections"]:
                base["duplicate_sections"].append(name)
            entries_by_section.setdefault(name, 0)
            base["max_section_length"] = max(base["max_section_length"], len(name))
            continue
        if "=" in raw:
            key_part, _, value_part = raw.partition("=")
        elif ":" in raw:
            key_part, _, value_part = raw.partition(":")
        else:
            findings.append("line %d: malformed line" % lineno)
            continue
        key = key_part.strip()
        value = value_part.strip()
        if not key:
            findings.append("line %d: empty key" % lineno)
            continue
        base["entry_count"] += 1
        if key not in keys:
            keys.append(key)
        pair_section = current_section if current_section is not None else ""
        pair = (pair_section, key)
        if pair in seen_pairs:
            findings.append("line %d: duplicate key: %s" % (lineno, key))
            if key not in base["duplicate_keys"]:
                base["duplicate_keys"].append(key)
        seen_pairs.add(pair)
        if current_section is None:
            base["default_entries"] += 1
            entries_by_section[""] = entries_by_section.get("", 0) + 1
        else:
            entries_by_section[current_section] = entries_by_section.get(current_section, 0) + 1
        base["max_key_length"] = max(base["max_key_length"], len(key))
        base["max_value_length"] = max(base["max_value_length"], len(value))
    base["sections"] = sections
    base["section_count"] = len(sections)
    base["entries_by_section"] = entries_by_section
    base["keys"] = keys
    base["key_count"] = len(keys)
    base["total_entries"] = base["entry_count"]
    base["findings"] = findings
    base["ok"] = not findings
    return base


# Aliases matching sibling-profiler naming conventions.
profile_text = profile_ini_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_ini_text(text), []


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
                print("ok: %s kind=%s sections=%d entries=%d keys=%d findings=%d" % (disp, prof["kind"], prof["section_count"], prof["total_entries"], prof["key_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        import json
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
