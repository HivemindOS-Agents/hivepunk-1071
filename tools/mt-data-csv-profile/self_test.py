"""Self-test for mt_data_csv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_data_csv_profile as m

CLEAN = "name,age,city\nAda,36,London\nBen,28,Paris\n"


def main():
    p = m.profile_csv_text(CLEAN)
    assert p == {"total_lines": 3, "blank_lines": 0,
                 "header": ["name", "age", "city"], "column_count": 3,
                 "duplicate_header_names": [], "empty_header_count": 0,
                 "data_row_count": 2, "valid_row_count": 2,
                 "missing_field_lines": [], "extra_field_lines": [],
                 "empty_cell_lines": [], "findings": [], "ok": True}, p
    # Empty and blank-only are findings.
    for txt, total, blank in (("", 0, 0), ("\n  \n", 2, 2)):
        p = m.profile_csv_text(txt)
        assert p["total_lines"] == total and p["blank_lines"] == blank, p
        assert p["header"] == [] and p["column_count"] == 0, p
        assert p["findings"] == ["empty file"] and p["ok"] is False, p
    # Header only: no data rows.
    p = m.profile_csv_text("a,b\n")
    assert p["data_row_count"] == 0 and p["valid_row_count"] == 0, p
    assert p["findings"] == ["no data rows"] and p["ok"] is False, p
    # Duplicate and empty headers.
    p = m.profile_csv_text("a,b,a,\n1,2,3,4\n")
    assert p["duplicate_header_names"] == ["a"], p
    assert p["empty_header_count"] == 1, p
    assert p["data_row_count"] == 1 and p["valid_row_count"] == 1, p
    assert p["findings"] == ["duplicate header: a", "empty header cell"], p
    # Header cells are stripped; duplicates after stripping count.
    p = m.profile_csv_text(" a , b ,a\n1,2,3\n")
    assert p["header"] == ["a", "b", "a"] and p["duplicate_header_names"] == ["a"], p
    # Missing fields, extra fields, empty cells (incl. whitespace-only).
    p = m.profile_csv_text("a,b,c\n1,2\n1,2,3,4\n1,,3\n1, ,3\n1,2,3\n")
    assert p["missing_field_lines"] == [2], p
    assert p["extra_field_lines"] == [3], p
    assert p["empty_cell_lines"] == [4, 5], p
    assert p["valid_row_count"] == 1 and p["data_row_count"] == 5, p
    assert p["findings"] == ["line 2: missing fields", "line 3: extra fields", "line 4: empty cell", "line 5: empty cell"], p
    # A short row with an empty cell gets both findings, missing first.
    p = m.profile_csv_text("a,b,c\n,2\n")
    assert p["findings"] == ["line 2: missing fields", "line 2: empty cell"], p
    assert p["valid_row_count"] == 0, p
    # Blank lines counted, not data rows; line numbers stay physical.
    p = m.profile_csv_text("\na,b\n\n1\n\n2,3\n")
    assert p["total_lines"] == 6 and p["blank_lines"] == 3, p
    assert p["data_row_count"] == 2 and p["missing_field_lines"] == [4], p
    assert p["findings"] == ["line 4: missing fields"], p
    # Quoted commas and quotes stay inside one cell.
    p = m.profile_csv_text('name,note\nAda,"hi, there"\nBen,"say ""hi"""\n')
    assert p["valid_row_count"] == 2 and p["findings"] == [] and p["ok"] is True, p
    # BOM ignored; single column works.
    p = m.profile_csv_text("\ufeffname\nAda\n")
    assert p["header"] == ["name"] and p["valid_row_count"] == 1, p
    # Unterminated quote is a parse-error finding, never a traceback.
    p = m.profile_csv_text('a,b\n"unclosed,x\n')
    assert p["ok"] is False and p["findings"], p
    assert p["findings"][-1].startswith("csv parse error:"), p
    # CRLF line endings.
    p = m.profile_csv_text("a,b\r\n1,2\r\n")
    assert p["total_lines"] == 2 and p["valid_row_count"] == 1 and p["ok"] is True, p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.csv"; bad.write_text("a,b\n1\n1,2,3\n", encoding="utf-8")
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
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["header"] == ["name", "age", "city"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
