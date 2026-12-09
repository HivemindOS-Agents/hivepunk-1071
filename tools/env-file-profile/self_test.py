"""Self-test for env_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import env_profile as m

CLEAN = "# comment\nAPP_NAME=example\nexport HOST=example\nPORT=8080\nEMPTY=\nQUOTED=\"x y\"\nSINGLE='a=b'\n"


def main():
    p = m.profile_env_text(CLEAN)
    assert p["keys"] == ["APP_NAME", "HOST", "PORT", "EMPTY", "QUOTED", "SINGLE"], p
    assert p["key_count"] == 6 and p["total_entries"] == 6, p
    assert p["empty_value_count"] == 1 and p["quoted_value_count"] == 2, p
    assert p["export_count"] == 1, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF and BOM handled.
    p = m.profile_env_text("\ufeffA=1\r\nB=2\r\n")
    assert p["ok"] is True and p["keys"] == ["A", "B"] and p["total_entries"] == 2, p
    # Empty and comment-only files.
    p = m.profile_env_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    p = m.profile_env_text("# only a comment\n\n")
    assert p["findings"] == ["empty file"], p
    # Malformed/invalid lines in line order; valid keys still counted.
    p = m.profile_env_text("just words\n= orphan\n9BAD=1\nexport\nGOOD=1\n")
    assert p["findings"] == [
        "line 1: malformed line (no '=' separator)",
        "line 2: empty key",
        "line 3: invalid key: 9BAD",
        "line 4: malformed line (export with no assignment)",
    ], p
    assert p["keys"] == ["GOOD"] and p["total_entries"] == 1 and p["export_count"] == 1 and p["ok"] is False, p
    # Duplicate key: finding, keys listed once, total counts both entries.
    p = m.profile_env_text("A=1\nA=2\nB=3\n")
    assert p["findings"] == ["duplicate key: A"], p
    assert p["keys"] == ["A", "B"] and p["key_count"] == 2 and p["total_entries"] == 3, p
    # Value containing '=' is data after the first separator; quoted empty counts as empty+quoted.
    p = m.profile_env_text("A=x=y:z\nB=''\nC=\"open\n")
    assert p["empty_value_count"] == 1 and p["quoted_value_count"] == 1 and p["ok"] is True, p
    # export with tab separator and dots/underscores in keys.
    p = m.profile_env_text("export\tA.B_C=1\n_plain=2\n")
    assert p["keys"] == ["A.B_C", "_plain"] and p["export_count"] == 1 and p["ok"] is True, p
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
        assert out["total_entries"] == 6 and out["keys"][0] == "APP_NAME", out
        # Values must not leak into the profile.
        assert "example" not in json.dumps(out) and "8080" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
