"""Self-test for ics_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ics_file_profile as m

CLEAN = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Test//EN\r\n"
    "BEGIN:VEVENT\r\nUID:e1@example\r\nDTSTART:20260101T090000Z\r\n"
    "DTEND:20260101T100000Z\r\nSUMMARY:Kickoff\r\nATTENDEE:mailto:a@example\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:e2@example\r\nDTSTART:20260102\r\nDURATION:PT1H\r\n"
    "SUMMARY:A longer planning session\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:e3@example\r\nDTSTART;TZID=Europe/London:20260103T120000\r\n"
    "DTEND:20260103T130000\r\nSUMMARY:Short\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"
)


def main():
    p = m.profile_ics_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["event_count"] == 3, p
    assert p["calendar_property_count"] == 2, p
    assert p["event_property_count"] == 5 + 4 + 4, p
    assert p["attendee_count"] == 1, p
    assert p["max_summary_length"] == len("A longer planning session"), p
    # BOM and a folded SUMMARY line (continuation joins, one space removed).
    folded = CLEAN.replace("SUMMARY:Kickoff", "SUMMARY:Kick\r\n off")
    p = m.profile_ics_text(chr(0xfeff) + folded)
    assert p["ok"] is True and p["total_entries"] == 3, p
    assert p["max_summary_length"] == len("A longer planning session"), p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_ics_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["codes"] == ["empty file"], p
    # Missing UID, flagged at the event start line.
    bad_uid = CLEAN.replace("UID:e1@example\r\n", "")
    p = m.profile_ics_text(bad_uid)
    assert p["findings"] == ["line 4: event missing UID"] and p["ok"] is False, p
    # Invalid DTSTART (bad month/day/time).
    bad_dt = CLEAN.replace("20260101T090000Z", "20261301T090000Z")
    p = m.profile_ics_text(bad_dt)
    assert p["findings"] == ["line 6: invalid DTSTART"], p
    # Event with neither DTEND nor DURATION.
    no_end = CLEAN.replace("DTEND:20260101T100000Z\r\n", "")
    p = m.profile_ics_text(no_end)
    assert p["findings"] == ["line 4: event missing DTEND and DURATION"], p
    # Missing DTSTART entirely. Second BEGIN:VEVENT is line 11
    # (line 12 is its UID line; removing DTSTART does not move it).
    no_start = CLEAN.replace("DTSTART:20260102\r\n", "")
    p = m.profile_ics_text(no_start)
    assert p["findings"] == ["line 11: event missing DTSTART"], p
    # Unterminated event and missing calendar end.
    p = m.profile_ics_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:x\nDTSTART:20260101\nDTEND:20260102\n")
    assert p["total_entries"] == 1 and p["ok"] is False, p
    assert "line 2: unterminated VEVENT" in p["findings"] and "missing END:VCALENDAR" in p["findings"], p
    # Missing calendar wrapper entirely.
    p = m.profile_ics_text("UID:x\nDTSTART:20260101\n")
    assert p["ok"] is False and p["findings"][0] == "line 1: missing BEGIN:VCALENDAR", p
    # Stray END:VEVENT.
    p = m.profile_ics_text("BEGIN:VCALENDAR\nEND:VEVENT\nEND:VCALENDAR\n")
    assert p["findings"] == ["line 2: END:VEVENT without BEGIN:VEVENT"], p
    # Invalid property line (no colon).
    p = m.profile_ics_text("BEGIN:VCALENDAR\nGIBBERISH\nEND:VCALENDAR\n")
    assert p["findings"] == ["line 2: invalid property line"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ics"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.ics"
        bad.write_text(CLEAN.replace("SUMMARY:Kickoff", "SUMMARY:SecretMeetingTitle"), encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.ics"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 0  # summary text alone is not a finding
        assert m.main([str(root / "nope.ics")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 3 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(bad))[1])
        assert "SecretMeetingTitle" not in dumped and "Kickoff" not in json.dumps(out), dumped
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
