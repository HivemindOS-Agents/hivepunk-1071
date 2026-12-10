"""Self-test for ics_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ics_data_profile as m

CLEAN = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:1\r\nSUMMARY:Hello\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nUID:2\r\nSUMMARY:World\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"


def main():
    p = m.profile_ics_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["component_count"] == 3, p
    assert p["event_count"] == 2, p
    assert p["components"] == ["VCALENDAR", "VEVENT"], p
    assert p["component_counts"] == {"VCALENDAR": 1, "VEVENT": 2}, p
    assert p["max_depth"] == 2, p
    assert "SUMMARY" in p["properties"] and "UID" in p["properties"], p
    assert p["property_count"] >= 8, p
    # Folded continuation line and parameters.
    folded = "BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY;LANGUAGE=en:Long\n title here\nEND:VEVENT\nEND:VCALENDAR\n"
    p = m.profile_ics_text(folded)
    assert p["ok"] is True and p["total_entries"] == 2, p
    assert p["codes"] == [], p
    # Empty / blank.
    for text in ("", "  \n\n"):
        p = m.profile_ics_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    # Missing wrapper.
    p = m.profile_ics_text("BEGIN:VEVENT\nUID:1\nEND:VEVENT\n")
    assert p["ok"] is False and any("VCALENDAR" in f for f in p["findings"]), p
    # Unbalanced / unclosed.
    p = m.profile_ics_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:1\nEND:VCALENDAR\n")
    assert p["ok"] is False and p["findings"], p
    p = m.profile_ics_text("BEGIN:VCALENDAR\nEND:VEVENT\nEND:VCALENDAR\n")
    assert p["ok"] is False and p["findings"], p
    # Malformed line without colon, no traceback.
    p = m.profile_ics_text("BEGIN:VCALENDAR\nNOTALINE\nEND:VCALENDAR\n")
    assert p["ok"] is False and any("malformed" in f for f in p["findings"]), p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ics"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.ics"
        secret.write_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:SecretValue123\nEND:VEVENT\nEND:VCALENDAR\n", encoding="utf-8")
        bad = root / "bad.ics"
        bad.write_text("BEGIN:VCALENDAR\nOOPS\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 3 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.ics"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.ics")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 3 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretValue123" not in dumped, dumped
        assert "Hello" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
