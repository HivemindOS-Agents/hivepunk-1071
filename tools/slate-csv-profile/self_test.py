"""Self-test for slate_csv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import slate_csv_profile as m

CLEAN = "name,age,city\nAda,36,London\nBen,28,Paris\n"


def main():
    p = m.profile_csv_text(CLEAN)
    assert p == {"total_lines": 3, "blank_lines": 0, "record_count": 2,
                 "header": ["name", "age", "city"],
                 "columns": ["name", "age", "city"], "column_count": 3,
                 "inconsistent_lines": [], "duplicate_header_names": [],
                 "duplicate_row_count": 0, "findings": [], "ok": True}, p
    # Empty file is a finding, with no header.
    p = m.profile_csv_text("")
    assert p["total_lines"] == 0 and p["record_count"] == 0, p
    assert p["header"] is None and p["column_count"] == 0, p
    assert p["findings"] == ["empty file"] and p["ok"] is False, p
    # Header only is clean; blank lines are skipped, not records.
    p = m.profile_csv_text("a,b\n\n1,2\n")
    assert p["blank_lines"] == 1 and p["record_count"] == 1 and p["ok"] is True, p
    # Bad widths, duplicate header, duplicate rows: exact order.
    p = m.profile_csv_text("a,b,a\n1,2\n\n1,2,3\n1,2,3\n")
    assert p["total_lines"] == 5 and p["blank_lines"] == 1, p
    assert p["record_count"] == 3 and p["column_count"] == 3, p
    assert p["duplicate_header_names"] == ["a"], p
    assert p["inconsistent_lines"] == [2], p
    assert p["duplicate_row_count"] == 1, p
    assert p["findings"] == ["duplicate header: a",
                              "line 2: expected 3 fields, got 2",
                              "duplicate rows: 1"], p
    assert p["ok"] is False, p
    # Quoted comma is one field, not two.
    p = m.profile_csv_text('name,note\nAda,"hi, there"\n')
    assert p["record_count"] == 1 and p["inconsistent_lines"] == [] and p["ok"] is True, p
    # BOM ignored; trailing spaces in header names stripped.
    p = m.profile_csv_text("\ufeffa, b \n1,2\n")
    assert p["header"] == ["a", "b"] and p["ok"] is True, p
    # Tab and semicolon delimiters.
    p = m.profile_csv_text("a\tb\n1\t2\n", delimiter="\t")
    assert p["header"] == ["a", "b"] and p["ok"] is True, p
    assert m._normalise_delimiter("tab") == "\t"
    assert m._normalise_delimiter("\\t") == "\t"
    assert m._normalise_delimiter(";") == ";"
    assert m._normalise_delimiter("bad") is None
    # Extra field is also inconsistent.
    p = m.profile_csv_text("a,b\n1,2,3\n")
    assert p["findings"] == ["line 2: expected 2 fields, got 3"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.csv"; bad.write_text("a,b,a\n1,2\n1,2\n", encoding="utf-8")
        tabs = root / "tabs.csv"; tabs.write_text("a\tb\n1\t2\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.csv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.csv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--delimiter"]) == 2
        assert m.main(["--delimiter", "bad", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--delimiter", "tab", str(tabs)]) == 0
        assert m.main(["--delimiter=\\t", str(tabs)]) == 0
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["header"] == ["name", "age", "city"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
