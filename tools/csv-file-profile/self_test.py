"""Self-test for csv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import csv_profile as m

CLEAN = 'name,city,note\nAda,\"Paris, FR\",\"line one\nline two\"\nBob,,plain\n'


def main():
    p = m.profile_csv_text(CLEAN)
    assert p["headers"] == ["name", "city", "note"], p
    assert p["column_count"] == 3 and p["row_count"] == 2 and p["total_entries"] == 2, p
    assert p["blank_rows"] == 0 and p["empty_cell_count"] == 1, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF and BOM handled; leading blank lines skipped before the header.
    p = m.profile_csv_text("\ufeffa,b\r\n1,2\r\n")
    assert p["ok"] is True and p["headers"] == ["a", "b"] and p["row_count"] == 1, p
    p = m.profile_csv_text("\n\na,b\n1,2\n\n3,4\n")
    assert p["headers"] == ["a", "b"] and p["row_count"] == 2 and p["blank_rows"] == 3 and p["ok"] is True, p
    # Empty and blank-only files.
    p = m.profile_csv_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    assert m.profile_csv_text("\n\n")["findings"] == ["empty file"]
    # Header only: clean, zero data rows.
    p = m.profile_csv_text("a,b,c\n")
    assert p["ok"] is True and p["row_count"] == 0 and p["column_count"] == 3, p
    # Ragged rows: findings in row order; valid rows still counted, empty cells still counted.
    p = m.profile_csv_text("a,b,c\n1,2\n3,4,5,6\n,2,3\n")
    assert p["findings"] == [
        "row 1 (line 2): expected 3 columns, found 2",
        "row 2 (line 3): expected 3 columns, found 4",
    ], p
    assert p["row_count"] == 3 and p["empty_cell_count"] == 1 and p["ok"] is False, p
    # Duplicate and empty header names.
    p = m.profile_csv_text("a,,a,b,\n1,2,3,4,5\n")
    assert p["findings"] == [
        "header column 2: empty name",
        "duplicate header: a",
        "header column 5: empty name",
    ], p
    assert p["headers"] == ["a", "", "a", "b", ""] and p["column_count"] == 5 and p["row_count"] == 1, p
    # Quoted empty cell counts as empty.
    p = m.profile_csv_text('a,b\n"",x\n')
    assert p["empty_cell_count"] == 1 and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"
        good.write_text(CLEAN, encoding="utf-8", newline="")
        bad = root / "bad.csv"
        bad.write_text("a,b\n1\n", encoding="utf-8", newline="")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.csv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.csv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 2 and out["headers"] == ["name", "city", "note"], out
        # Cell values must not leak into the profile.
        dumped = json.dumps(out)
        assert "Ada" not in dumped and "Paris" not in dumped and "line one" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
