"""Self-test for mt_env_file_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_env_file_check as m

CLEAN = "# heading\nAPP_NAME=demo\n\nexport DEBUG=1\nEMPTY_QUOTED=\"\"\nNOTE=hello # world\n"


def main():
    p = m.profile_env_text(CLEAN)
    assert p == {"total_lines": 6, "blank_lines": 1, "comment_lines": 1,
                 "entry_count": 4, "valid_count": 4,
                 "keys": ["APP_NAME", "DEBUG", "EMPTY_QUOTED", "NOTE"],
                 "missing_equals_lines": [], "invalid_key_lines": [],
                 "empty_value_lines": [], "duplicate_key_lines": [],
                 "duplicate_keys": [], "duplicate_key_count": 0,
                 "export_lines": [4], "leading_whitespace_lines": [],
                 "trailing_whitespace_lines": [],
                 "whitespace_around_equals_lines": [],
                 "findings": [], "ok": True}, p
    # Empty and comment/blank-only are findings.
    p = m.profile_env_text("")
    assert p["total_lines"] == 0 and p["entry_count"] == 0, p
    assert p["findings"] == ["empty file"] and p["ok"] is False, p
    p = m.profile_env_text("# only\n\n  \n")
    assert p["comment_lines"] == 1 and p["blank_lines"] == 2, p
    assert p["findings"] == ["empty file"], p
    # Missing '='.
    p = m.profile_env_text("JUSTKEY\n")
    assert p["entry_count"] == 1 and p["valid_count"] == 0, p
    assert p["missing_equals_lines"] == [1] and p["keys"] == [], p
    assert p["findings"] == ["line 1: missing '='"], p
    # Invalid keys: digit start, dash, empty key, dot.
    for bad in ("1BAD=x\n", "BAD-KEY=x\n", "=x\n", "A.B=x\n"):
        p = m.profile_env_text(bad)
        assert p["invalid_key_lines"] == [1] and p["valid_count"] == 0, (bad, p)
        assert p["findings"] == ["line 1: invalid key"], (bad, p)
        assert p["keys"] == [], (bad, p)
    # Underscore-start and digits inside keys are valid.
    p = m.profile_env_text("_PRIVATE=1\nA1_B=2\n")
    assert p["valid_count"] == 2 and p["keys"] == ["A1_B", "_PRIVATE"], p
    assert p["findings"] == [] and p["ok"] is True, p
    # Empty values: bare and whitespace-only; quoted empty is not empty.
    p = m.profile_env_text("A=\nB=   \nC=\"\"\n")
    assert p["empty_value_lines"] == [1, 2], p
    assert p["whitespace_around_equals_lines"] == [2], p
    assert p["trailing_whitespace_lines"] == [2], p
    assert p["findings"] == ["line 1: empty value", "line 2: whitespace around '='", "line 2: trailing whitespace", "line 2: empty value"], p
    assert p["valid_count"] == 1 and p["keys"] == ["A", "B", "C"], p
    # Duplicate keys: extra occurrences, incl. via export.
    p = m.profile_env_text("A=1\nB=2\nA=3\nexport A=4\n")
    assert p["duplicate_key_count"] == 2 and p["duplicate_keys"] == ["A"], p
    assert p["duplicate_key_lines"] == [3, 4] and p["export_lines"] == [4], p
    assert p["findings"] == ["line 3: duplicate key: A", "line 4: duplicate key: A"], p
    assert p["valid_count"] == 2 and p["keys"] == ["A", "B"], p
    # Whitespace: leading, around '=', trailing (exact order/codes).
    p = m.profile_env_text(" A=1\nB =2\nC= 3\nD=4 \n")
    assert p["leading_whitespace_lines"] == [1], p
    assert p["whitespace_around_equals_lines"] == [2, 3], p
    assert p["trailing_whitespace_lines"] == [4], p
    assert p["findings"] == ["line 1: leading whitespace", "line 2: whitespace around '='", "line 3: whitespace around '='", "line 4: trailing whitespace"], p
    assert p["valid_count"] == 0 and p["keys"] == ["A", "B", "C", "D"], p
    # Tab leading and export with tab separator.
    p = m.profile_env_text("\tA=1\nexport\tB=2\n")
    assert p["leading_whitespace_lines"] == [1] and p["export_lines"] == [2], p
    assert p["keys"] == ["A", "B"] and p["valid_count"] == 1, p
    # Indented comment counted; '#' in a value is not a comment.
    p = m.profile_env_text("  # note\nA=x#y\n")
    assert p["comment_lines"] == 1 and p["entry_count"] == 1 and p["findings"] == [], p
    # Value may contain further '=' characters.
    p = m.profile_env_text("A=b=c=d\n")
    assert p["valid_count"] == 1 and p["findings"] == [], p
    # BOM ignored.
    p = m.profile_env_text("\ufeffA=1\n")
    assert p["valid_count"] == 1 and p["findings"] == [], p
    # Mixed file: absolute line numbers across blanks/comments.
    p = m.profile_env_text("# c\n\nGOOD=1\nNOEQUALS\n9BAD=x\nGOOD=2\n")
    assert p["total_lines"] == 6 and p["entry_count"] == 4 and p["valid_count"] == 1, p
    assert p["findings"] == ["line 4: missing '='", "line 5: invalid key", "line 6: duplicate key: GOOD"], p
    # 'export' without a following key/value is a missing-'=' entry, still counted as export.
    p = m.profile_env_text("export \n")
    assert p["export_lines"] == [1] and p["missing_equals_lines"] == [1], p
    assert p["findings"] == ["line 1: missing '='"], p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.env"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.env"; bad.write_text("A=1\nA=2\nNOPE\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.env"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.env")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["keys"] == ["APP_NAME", "DEBUG", "EMPTY_QUOTED", "NOTE"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
