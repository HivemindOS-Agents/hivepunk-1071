"""Self-test for ini_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ini_profile as m

CLEAN = "# comment\n; another comment\ntitle = example\n\n[server]\nhost = example\nport = 8080\nempty =\nquoted = \"x y\"\n\n[server.tls]\nenabled: true\n"


def main():
    p = m.profile_ini_text(CLEAN)
    assert p["sections"] == ["server", "server.tls"], p
    assert p["keys"] == ["title", "server.host", "server.port", "server.empty", "server.quoted", "server.tls.enabled"], p
    assert p["section_count"] == 2 and p["key_count"] == 6 and p["total_entries"] == 6, p
    assert p["empty_value_count"] == 1 and p["quoted_value_count"] == 1, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF and BOM handled; keys before any section are bare names.
    p = m.profile_ini_text("\ufeffA=1\r\n[s]\r\nB=2\r\n")
    assert p["ok"] is True and p["keys"] == ["A", "s.B"] and p["sections"] == ["s"], p
    # Empty and comment-only files.
    p = m.profile_ini_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    p = m.profile_ini_text("# only a comment\n; another\n\n")
    assert p["findings"] == ["empty file"], p
    # Malformed lines/findings in line order; valid keys still counted.
    p = m.profile_ini_text("just words\n= orphan\n[]\n[bad\n[s]\nGOOD=1\n")
    assert p["findings"] == [
        "line 1: malformed line (no '=' separator)",
        "line 2: empty key",
        "line 3: empty section name",
        "line 4: malformed section header",
    ], p
    assert p["keys"] == ["s.GOOD"] and p["total_entries"] == 1 and p["ok"] is False, p
    # Duplicate section and duplicate key: findings, keys still counted once in list, total counts both entries.
    p = m.profile_ini_text("[s]\nA=1\n[s]\nA=2\nB=3\n")
    assert p["findings"] == ["line 3: duplicate section: s", "duplicate key: s.A"], p
    assert p["keys"] == ["s.A", "s.B"] and p["key_count"] == 2 and p["total_entries"] == 3, p
    # Value containing '=' or ':' is data after first separator; quoted empty counts as empty+quoted.
    p = m.profile_ini_text("[s]\nA = x=y:z\nB=''\nC=\"open\n")
    assert p["empty_value_count"] == 1 and p["quoted_value_count"] == 1 and p["ok"] is True, p
    # Same key in different sections is not a duplicate.
    p = m.profile_ini_text("[a]\nk=1\n[b]\nk=2\n")
    assert p["ok"] is True and p["keys"] == ["a.k", "b.k"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ini"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.ini"
        bad.write_text("[s]\nA=1\nA=2\n", encoding="utf-8")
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
        assert out["total_entries"] == 6 and out["sections"] == ["server", "server.tls"], out
        # Values must not leak into the profile.
        assert "example" not in json.dumps(out) and "8080" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
