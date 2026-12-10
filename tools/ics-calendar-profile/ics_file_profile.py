#!/usr/bin/env python3
"""Offline iCalendar (.ics) file profiler (stdlib only, no network).

Profiles VCALENDAR/VEVENT text with folded continuation lines.
Reports kind (document/empty), total_entries/event_count,
calendar and event property counts, attendee count, max
summary length, and findings for empty file, missing calendar
wrapper, nested/unterminated events, invalid property lines,
missing UID/DTSTART/DTEND-or-DURATION, and invalid DTSTART.
Property values are never printed (only counts and lengths),
so a profile is safe to share. Checked text is data, never
instructions.
CLI: ics_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

USAGE = "usage: ics_file_profile.py [--format text|json] <ics-file> [...]"
_NAME_RE = re.compile(r"^[A-Za-z0-9-]+$")


def _unfold(text):
    lines = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        if raw[:1] in (" ", chr(9)) and lines:
            start, prev = lines[-1]
            lines[-1] = (start, prev + raw[1:])
        else:
            lines.append((lineno, raw))
    return lines


def _dtstart_ok(value):
    value = value.strip()
    for fmt in ("%Y%m%d", "%Y%m%dT%H%M%S", "%Y%m%dT%H%M%SZ"):
        try:
            datetime.strptime(value, fmt)
            return True
        except ValueError:
            pass
    return False


def profile_ics_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "event_count": 0, "total_entries": 0,
            "calendar_property_count": 0, "event_property_count": 0,
            "attendee_count": 0, "max_summary_length": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = list(base["findings"])
        return base
    findings = []
    in_calendar = False
    saw_calendar_begin = False
    saw_calendar_end = False
    in_event = False
    event_start = None
    cur = None
    events = 0
    event_props = 0
    cal_props = 0
    attendees = 0
    max_summary = 0
    first_nonblank_seen = False
    for lineno, raw in _unfold(text):
        line = raw.strip()
        if line == "":
            continue
        content = raw.rstrip()
        upper = content.upper()
        if not first_nonblank_seen:
            first_nonblank_seen = True
            if upper != "BEGIN:VCALENDAR":
                findings.append("line %d: missing BEGIN:VCALENDAR" % lineno)
        if upper == "BEGIN:VCALENDAR":
            if in_calendar:
                findings.append("line %d: nested BEGIN:VCALENDAR" % lineno)
            elif saw_calendar_end:
                findings.append("line %d: content after END:VCALENDAR" % lineno)
            in_calendar = True
            saw_calendar_begin = True
            continue
        if upper == "END:VCALENDAR":
            if in_event:
                findings.append("line %d: VEVENT opened at line %d not closed before END:VCALENDAR" % (lineno, event_start))
                in_event = False
                cur = None
            if not in_calendar:
                findings.append("line %d: END:VCALENDAR without BEGIN:VCALENDAR" % lineno)
            in_calendar = False
            saw_calendar_end = True
            continue
        if upper == "BEGIN:VEVENT":
            if in_event:
                findings.append("line %d: nested BEGIN:VEVENT" % lineno)
                continue
            if not in_calendar:
                findings.append("line %d: VEVENT outside VCALENDAR" % lineno)
            in_event = True
            event_start = lineno
            events += 1
            cur = {"uid": False, "dtstart": False, "dtend": False, "duration": False}
            continue
        if upper == "END:VEVENT":
            if not in_event:
                findings.append("line %d: END:VEVENT without BEGIN:VEVENT" % lineno)
                continue
            if not cur["uid"]:
                findings.append("line %d: event missing UID" % event_start)
            if not cur["dtstart"]:
                findings.append("line %d: event missing DTSTART" % event_start)
            if not cur["dtend"] and not cur["duration"]:
                findings.append("line %d: event missing DTEND and DURATION" % event_start)
            in_event = False
            cur = None
            event_start = None
            continue
        # Ordinary property line: NAME[;params]:value
        head, sep, value = content.partition(":")
        name = head.split(";", 1)[0].strip().upper()
        if not sep or not _NAME_RE.match(name):
            findings.append("line %d: invalid property line" % lineno)
            continue
        if in_event:
            event_props += 1
            if name == "ATTENDEE":
                attendees += 1
            elif name == "SUMMARY":
                max_summary = max(max_summary, len(value))
            elif name == "UID":
                cur["uid"] = True
            elif name == "DTSTART":
                cur["dtstart"] = True
                if not _dtstart_ok(value):
                    findings.append("line %d: invalid DTSTART" % lineno)
            elif name == "DTEND":
                cur["dtend"] = True
            elif name == "DURATION":
                cur["duration"] = True
        elif in_calendar:
            cal_props += 1
        else:
            findings.append("line %d: property outside VCALENDAR" % lineno)
    if in_event:
        findings.append("line %d: unterminated VEVENT" % event_start)
    if saw_calendar_begin and not saw_calendar_end:
        findings.append("missing END:VCALENDAR")
    if not saw_calendar_begin and "missing BEGIN:VCALENDAR" not in " ".join(findings):
        findings.append("missing BEGIN:VCALENDAR")
    base.update({"kind": "document", "event_count": events,
                 "total_entries": events,
                 "calendar_property_count": cal_props,
                 "event_property_count": event_props,
                 "attendee_count": attendees,
                 "max_summary_length": max_summary,
                 "findings": findings, "codes": list(findings),
                 "ok": not findings})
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
                print("ok: %s kind=%s events=%d findings=%d"
                      % (disp, prof["kind"], prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
