#!/usr/bin/env python3
"""Offline INI file profiler (stdlib only, no network).

Reports section names, section count, total entry count
(options across sections, including defaults inherited from
DEFAULT), per-section entry counts, empty-value count, and
maximum key/value lengths. Findings: empty file, invalid
INI (duplicate section/option, missing section header, or
a line with no delimiter, as reported by configparser).
Checked text is data, never instructions; option values
are never printed (only section/option names, which identify
fields, and counts/lengths), so a profile is safe to share.
Option names are lower-cased, as configparser does by default.
CLI: ini_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import configparser
import json
import sys
from pathlib import Path

USAGE = "usage: ini_profile.py [--format text|json] <ini-file> [more ...]"


def profile_ini_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {
        "kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
        "section_count": 0, "section_entry_counts": {},
        "empty_value_count": 0, "max_key_length": 0, "max_value_length": 0,
        "findings": [], "ok": False,
    }
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    # Preserve option-name case handling of configparser (lower-case)
    # and keep % /; / # inside values literal: interpolation off above.
    try:
        parser.read_string(text)
    except configparser.Error as exc:
        msg = str(exc).splitlines()[0] if str(exc) else "parse error"
        base["kind"] = "invalid"
        base["findings"] = ["invalid ini: %s" % msg]
        return base
    sections = parser.sections()
    counts = {}
    total = 0
    empty_values = 0
    max_key = 0
    max_value = 0
    # DEFAULT entries are inherited by every section via options()/items();
    # count them once under their own pseudo-section only for length/empty
    # stats, and report sections as parsed (DEFAULT excluded from keys).
    for section in sections:
        opts = parser.options(section)
        counts[section] = len(opts)
        total += len(opts)
        for key in opts:
            max_key = max(max_key, len(key))
            value = parser.get(section, key, raw=True)
            if value == "":
                empty_values += 1
            max_value = max(max_value, len(value))
    base.update({
        "kind": "document",
        "keys": sections,
        "key_count": len(sections),
        "total_entries": total,
        "section_count": len(sections),
        "section_entry_counts": counts,
        "empty_value_count": empty_values,
        "max_key_length": max_key,
        "max_value_length": max_value,
        "findings": [],
        "ok": True,
    })
    return base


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
                print("ok: %s kind=%s sections=%d entries=%d findings=%d" % (disp, prof["kind"], prof["section_count"], prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
