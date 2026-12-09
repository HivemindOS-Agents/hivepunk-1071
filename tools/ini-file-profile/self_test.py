"""Self-test for ini_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ini_profile as m

CLEAN = (
    "[server]\n"
    "host = example.invalid\n"
    "port = 8080\n"
    "secret_note = do-not-leak-value\n"
    "\n"
    "[empty_section]\n"
    "\n"
    "[client]\n"
    "enabled =\n"
    "retries: 3\n"
)


def main():
    p = m.profile_ini_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["server", "empty_section", "client"] and p["key_count"] == 3, p
    assert p["section_count"] == 3 and p["total_entries"] == 5, p
    assert p["section_entry_counts"] == {"server": 3, "empty_section": 0, "client": 2}, p
    assert p["empty_value_count"] == 1, p
    assert p["max_key_length"] == len("secret_note"), p
    # Longest CLEAN value is 'do-not-leak-value' (17), not 'example.invalid' (15).
    assert p["max_value_length"] == len("do-not-leak-value"), p
    # '%' is literal (no interpolation), ';' and '#' full-line comments ignored.
    p = m.profile_ini_text("; comment\n# another\n[s]\nratio = 50%\npath = a;b\n")
    assert p["ok"] is True and p["total_entries"] == 2, p
    assert p["max_value_length"] == len("a;b"), p
    # Option names lower-cased by configparser; section names keep case.
    p = m.profile_ini_text("[MySection]\nKeyName = v\n")
    assert p["keys"] == ["MySection"] and p["max_key_length"] == len("keyname"), p
    # DEFAULT values are inherited into each section's option count;
    # DEFAULT itself is not listed as a section key.
    p = m.profile_ini_text("[DEFAULT]\nshared = x-secret\n[a]\none = 1\n[b]\ntwo = 2\n")
    assert p["keys"] == ["a", "b"] and p["section_count"] == 2, p
    assert p["section_entry_counts"] == {"a": 2, "b": 2} and p["total_entries"] == 4, p
    assert "x-secret" not in json.dumps(p), p
    # BOM handled; comment/section-only file is clean with zero entries.
    p = m.profile_ini_text(chr(0xfeff) + "; only a comment\n[lonely]\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["keys"] == ["lonely"], p
    # Empty and blank-only files.
    for text in ("", "  \n\t \n"):
        p = m.profile_ini_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["keys"] == [], p
    # Invalid: no section header, duplicate section, duplicate option,
    # and a line with no delimiter -- one finding each, no traceback.
    for text in ("key = value\n", "[s]\na=1\n[s]\nb=2\n", "[s]\na=1\na=2\n", "[s]\nbareword\n"):
        p = m.profile_ini_text(text)
        assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
        assert p["findings"][0].startswith("invalid ini: "), p
        assert p["total_entries"] == 0 and p["keys"] == [], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ini"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.ini"
        bad.write_text("orphan = 1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.ini"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.ini")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 5 and out["keys"] == ["server", "empty_section", "client"], out
        dumped = json.dumps(out)
        assert "do-not-leak-value" not in dumped and "example.invalid" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
