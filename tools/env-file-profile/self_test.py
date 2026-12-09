"""Self-test for env_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import env_profile as m

CLEAN = "# comment\nHOST=example\nport = 8080\nEMPTY=\nexport TOKEN='abc'\nQUOTED=\"x y\"\nBLANKQ=\"\"\n"


def main():
    p = m.profile_env_text(CLEAN)
    assert p["keys"] == ["HOST", "port", "EMPTY", "TOKEN", "QUOTED", "BLANKQ"], p
    assert p["key_count"] == 6 and p["total_entries"] == 6, p
    assert p["empty_value_count"] == 2 and p["quoted_value_count"] == 3, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF and BOM handled.
    p = m.profile_env_text("\ufeffA=1\r\nB=2\r\n")
    assert p["ok"] is True and p["keys"] == ["A", "B"], p
    # Empty file and comments-only.
    p = m.profile_env_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    p = m.profile_env_text("# only a comment\n\n")
    assert p["findings"] == ["empty file"], p
    # Malformed, empty key, invalid key in line order; valid keys still counted.
    p = m.profile_env_text("just words\n= orphan\n9BAD=x\nBAD-KEY=y\nGOOD=1\n")
    assert p["findings"] == [
        "line 1: malformed line (no '=' separator)",
        "line 2: empty key",
        "line 3: invalid key: 9BAD",
        "line 4: invalid key: BAD-KEY",
    ], p
    assert p["keys"] == ["GOOD"] and p["total_entries"] == 1 and p["ok"] is False, p
    # Duplicate key: finding, unique keys list, total counts both entries.
    p = m.profile_env_text("A=1\nB=2\nA=3\n")
    assert p["findings"] == ["duplicate key: A"], p
    assert p["keys"] == ["A", "B"] and p["key_count"] == 2 and p["total_entries"] == 3, p
    # export with tab, spaces around key, value containing '=' is data.
    p = m.profile_env_text("export\tA = x=y=z\n")
    assert p["ok"] is True and p["keys"] == ["A"] and p["empty_value_count"] == 0, p
    # Single-quoted empty counts as empty and quoted; unmatched quote is unquoted.
    p = m.profile_env_text("A=''\nB=\"open\n")
    assert p["empty_value_count"] == 1 and p["quoted_value_count"] == 1 and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.env"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.env"
        bad.write_text("A=1\nA=2\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.env"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.env")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["key_count"] == 6 and out["empty_value_count"] == 2, out
        # Values must not leak into the profile.
        assert "example" not in json.dumps(out) and "abc" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
