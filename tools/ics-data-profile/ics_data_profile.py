#!/usr/bin/env python3
"""Offline iCalendar data profiler (stdlib only, no network).

Profiles ICS text: component and property counts, nesting
depth and lengths. Property values are never printed, so
a profile is safe to share. Checked text is data, never
instructions.
CLI: ics_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: ics_data_profile.py [--format text|json] <ics-file> [...]"


def _unfold(text):
    text = text.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10))
    lines = []
    for raw in text.split(chr(10)):
        if raw[:1] in (" ", chr(9)) and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    return lines


def profile_ics_text(text):
    base = {"kind": "empty", "total_entries": 0, "component_count": 0,
            "event_count": 0, "property_count": 0, "components": [],
            "properties": [], "component_counts": {}, "max_depth": 0,
            "max_line_length": 0, "findings": [], "codes": [], "ok": False}
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    if chr(0) in text:
        base["findings"] = ["invalid calendar"]
        base["codes"] = ["invalid calendar"]
        return base
    raw_lines = [ln for ln in text.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10)).split(chr(10)) if ln]
    max_line = max((len(ln) for ln in raw_lines), default=0)
    lines = [ln for ln in _unfold(text) if ln.strip()]
    findings = []
    stack = []
    components = []
    counts = {}
    properties = set()
    property_count = 0
    max_depth = 0
    seen_wrapper = False
    for ln in lines:
        if ":" not in ln:
            findings.append("malformed line: " + ln[:40])
            continue
        head = ln.split(":", 1)[0]
        name = head.split(";", 1)[0].strip().upper()
        if not name:
            findings.append("malformed line: " + ln[:40])
            continue
        value = ln.split(":", 1)[1].strip().upper()
        properties.add(name)
        property_count += 1
        if name == "BEGIN":
            comp = value
            if not comp:
                findings.append("malformed BEGIN")
                continue
            stack.append(comp)
            components.append(comp)
            counts[comp] = counts.get(comp, 0) + 1
            max_depth = max(max_depth, len(stack))
            if comp == "VCALENDAR" and len(stack) == 1:
                seen_wrapper = True
        elif name == "END":
            if not stack or stack[-1] != value:
                findings.append("unbalanced END: " + (value or "?"))
            else:
                stack.pop()
        # other properties are counted only
    if stack:
        findings.append("unclosed component: " + stack[-1])
    if not seen_wrapper:
        findings.append("missing BEGIN:VCALENDAR")
    if components and components[0] != "VCALENDAR":
        if "missing BEGIN:VCALENDAR" not in findings:
            findings.append("missing BEGIN:VCALENDAR")
    total = len(components) if not findings else len(components)
    # On a clean file findings is empty, so codes is empty too;
    # total_entries is the validated component count (e.g. 3 for
    # VCALENDAR + 2 VEVENT), not raw line or BEGIN-keyword counts.
    ok = not findings
    base.update({"kind": "document" if components else "empty",
                 "total_entries": total, "component_count": len(components),
                 "event_count": counts.get("VEVENT", 0),
                 "property_count": property_count,
                 "components": sorted(set(components)),
                 "properties": sorted(properties),
                 "component_counts": dict(sorted(counts.items())),
                 "max_depth": max_depth, "max_line_length": max_line,
                 "findings": findings, "codes": list(findings), "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_ics_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_ics_text(text), []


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
                print("ok: %s kind=%s entries=%d events=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["event_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
