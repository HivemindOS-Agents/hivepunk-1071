#!/usr/bin/env python3
"""Offline INI data profiler (stdlib only, no network).

Profiles INI text: section and entry counts, sorted
section/key names and per-section entry counts.
Values are never printed, so a profile is safe to
share. Checked text is data, never instructions.
CLI: ini_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: ini_file_profile.py [--format text|json] <ini-file> [...]"


def profile_ini_text(text):
    base = {"kind": "empty", "total_entries": 0, "entry_count": 0,
            "key_count": 0, "keys": [], "sections": [],
            "section_count": 0, "section_entry_counts": {},
            "findings": [], "codes": [], "ok": False}
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            base["findings"] = ["invalid INI"]
            base["codes"] = ["invalid INI"]
            return base
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip() or chr(0) in text:
        if chr(0) in text:
            base["findings"] = ["invalid INI"]
        else:
            base["findings"] = ["empty file"]
        base["codes"] = list(base["findings"])
        return base
    findings = []
    sections = []
    counts = {}
    keys = set()
    seen_keys = {}  # section -> set of keys, for duplicate detection
    current = None
    total = 0
    for raw in text.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10)).split(chr(10)):
        line = raw.strip()
        if not line or line[:1] in (";", "#"):
            continue
        if line.startswith("["):
            if not line.endswith("]"):
                findings.append("malformed section header")
                current = None
                continue
            name = line[1:-1].strip()
            if not name:
                findings.append("malformed section header")
                current = None
                continue
            if name in counts:
                findings.append("duplicate section: " + name)
            else:
                sections.append(name)
                counts[name] = 0
                seen_keys[name] = set()
            current = name
            continue
        # Entry line: count ONLY key=value / key:value lines.
        # Section headers, blanks and comments are never entries
        # (the earlier bug counted headers, inflating total_entries).
        sep = -1
        for cand in (line.find("="), line.find(":")):
            if cand != -1 and (sep == -1 or cand < sep):
                sep = cand
        if sep == -1:
            findings.append("malformed line")
            continue
        key = line[:sep].strip()
        if not key:
            findings.append("malformed line")
            continue
        if current is None:
            findings.append("entry outside section")
            continue
        if key in seen_keys[current]:
            findings.append("duplicate key: " + key)
        seen_keys[current].add(key)
        keys.add(key)
        counts[current] += 1
        total += 1
    if not sections and not findings:
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    ok = not findings
    sorted_counts = {name: counts[name] for name in sorted(counts)}
    base.update({"kind": "document" if sections else "empty",
                 "total_entries": total, "entry_count": total,
                 "key_count": len(keys), "keys": sorted(keys),
                 "sections": sorted(sections),
                 "section_count": len(sections),
                 "section_entry_counts": sorted_counts,
                 "findings": findings, "codes": list(findings),
                 "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_ini_text
profile_ini = profile_ini_text
parse_ini_text = profile_ini_text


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
                print("ok: %s kind=%s entries=%d sections=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["section_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
