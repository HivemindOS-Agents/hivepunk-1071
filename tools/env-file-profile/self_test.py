"""Self-test for env_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import env_file_profile as m

CLEAN = "# demo\nNAME=Ada\nPORT=8080\n\nexport DEBUG=true\nGREETING=\"hello = world\"\nEMPTYISH='x'\n"


def main():
    p = m.profile_env_text(CLEAN)
    assert p["total_lines"] == 7 and p["blank_lines"] == 1 and p["comment_lines"] == 1, p
    assert p["entry_count"] == 5 and p["keys"] == ["NAME", "PORT", "DEBUG", "GREETING", "EMPTYISH"], p
    assert p["unique_keys"] == ["DEBUG", "EMPTYISH", "GREETING", "NAME", "PORT"], p
    assert p["duplicate_keys"] == [] and p["empty_value_keys"] == [] and p["invalid_lines"] == [], p
    assert p["findings"] == [] and p["ok"] is True, p
    # Empty file.
    p = m.profile_env_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["entry_count"] == 0, p
    # Mixed: duplicate, empty values (bare and quoted), invalid and empty-key lines.
    p = m.profile_env_text("A=1\nA=2\nB=\nC=\"\"\nno-equals\n=orphan\nD = spaced \n# note\n\n")
    assert p["total_lines"] == 9 and p["blank_lines"] == 1 and p["comment_lines"] == 1, p
    assert p["keys"] == ["A", "A", "B", "C", "D"], p
    assert p["duplicate_keys"] == ["A"] and p["empty_value_keys"] == ["B", "C"], p
    assert p["invalid_lines"] == [5, 6], p
    assert p["findings"] == ["line 5: no '='", "line 6: empty key", "duplicate key: A"], p
    assert p["ok"] is False, p
    # CRLF, BOM, '=' inside unquoted value, export with extra spaces.
    p = m.profile_env_text("\ufeffexport  TOKEN=a=b=c\r\nPLAIN=1\r\n")
    assert p["keys"] == ["TOKEN", "PLAIN"] and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.env"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.env"
        bad.write_text("A=1\nA=2\nnope\n", encoding="utf-8")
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
        assert out["entry_count"] == 5 and "DEBUG" in out["keys"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
