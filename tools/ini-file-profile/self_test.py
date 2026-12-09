"""Self-test for ini_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ini_profile as m

CLEAN = "; comment\n[server]\nhost = example\nport = 8080\n\n[paths]\nroot=/srv\nempty-note =\n"


def main():
    p = m.profile_ini_text(CLEAN)
    assert p["sections"] == ["server", "paths"] and p["section_count"] == 2, p
    assert p["keys_by_section"] == {"server": ["host", "port"], "paths": ["root", "empty-note"]}, p
    assert p["key_count"] == 4 and p["empty_value_count"] == 1, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF, BOM, hash comment, colon separator.
    p = m.profile_ini_text("\ufeff# c\r\n[s]\r\na: 1\r\n")
    assert p["ok"] is True and p["keys_by_section"] == {"s": ["a"]}, p
    # Empty file.
    p = m.profile_ini_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False, p
    assert p["sections"] == [] and p["key_count"] == 0, p
    # Comments-only is also an empty profile.
    p = m.profile_ini_text("; only a comment\n")
    assert p["findings"] == ["empty file"], p
    # Key before section, malformed line, empty key, in line order.
    p = m.profile_ini_text("early = 1\njust words\n[s]\n= orphan\nok = 2\n")
    assert p["findings"] == [
        "line 1: key before any section: early",
        "line 2: malformed line (no key/value separator)",
        "line 4: empty key",
    ], p
    assert p["key_count"] == 1 and p["ok"] is False, p
    # Duplicate section and duplicate key within a section; same key in
    # different sections is fine. Fixture has 4 key lines total
    # (x,x,x,y); duplicate key still counts toward key_count, so 4 not 5.
    p = m.profile_ini_text("[a]\nx = 1\nx = 2\n[b]\nx = 3\n[a]\ny = 4\n")
    assert p["findings"] == ["duplicate key in section a: x", "duplicate section: a"], p
    assert p["sections"] == ["a", "b"] and p["key_count"] == 4, p
    # Malformed section headers.
    p = m.profile_ini_text("[broken\n[]\n[s]\nk = v\n")
    assert p["findings"] == [
        "line 1: malformed section header",
        "line 2: malformed section header",
    ], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ini"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.ini"
        bad.write_text("[a]\nx = 1\nx = 2\n", encoding="utf-8")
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
        assert out["section_count"] == 2 and out["empty_value_count"] == 1, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
