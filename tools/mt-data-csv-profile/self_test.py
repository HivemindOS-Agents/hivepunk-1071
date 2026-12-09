"""Self-test for mt_data_csv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_data_csv_profile as m

VALID = "name,age,city\nAda,36,London\nBo,41,Paris\n"


def main():
    # valid profile, exact values
    p = m.profile_csv_text(VALID)
    assert p == {"columns": ["name", "age", "city"], "row_count": 2,
                 "missing_by_column": {"name": 0, "age": 0, "city": 0},
                 "empty_by_column": {"name": 0, "age": 0, "city": 0},
                 "duplicate_row_count": 0, "ragged_rows": 0,
                 "findings": []}, p
    # empty text / header only
    assert m.profile_csv_text("")["findings"] == ["empty file"]
    assert m.profile_csv_text("a,b\n")["row_count"] == 1
    # missing cells counted per column
    p = m.profile_csv_text("a,b\n1,\n,2\n,\n")
    assert p["missing_by_column"] == {"a": 2, "b": 2}, p
    # duplicate data row (extra occurrences)
    p = m.profile_csv_text("a,b\n1,2\n1,2\n1,2\n3,4\n")
    assert p["duplicate_row_count"] == 2, p
    assert "duplicate rows: 2" in p["findings"]
    # ragged short and long rows
    p = m.profile_csv_text("a,b,c\n1,2\n1,2,3,4\n1,2,3\n")
    assert p["ragged_rows"] == 2, p
    assert p["missing_by_column"] == {"a": 0, "b": 0, "c": 1}, p
    assert len(p["findings"]) == 2
    # duplicate column names
    p = m.profile_csv_text("a,a,b\n1,2,3\n")
    assert p["findings"] == ["duplicate column: a"], p
    # BOM and alternate delimiter
    assert m.profile_csv_text("\ufeffa,b\n1,2\n")["columns"] == ["a", "b"]
    p = m.profile_csv_text("a;b\n1;2\n", delimiter=";")
    assert p["columns"] == ["a", "b"] and p["row_count"] == 1, p
    # quoted commas are one field
    p = m.profile_csv_text('a,b\n"x,y",2\n')
    assert p["ragged_rows"] == 0 and p["missing_by_column"] == {"a": 0, "b": 0}, p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"; good.write_text(VALID, encoding="utf-8")
        bad = root / "bad.csv"; bad.write_text("a,b\n1\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["row_count"] == 2
        assert m.profile_path(str(root / "nope.csv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.csv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--delimiter"]) == 2
        assert m.main(["--delimiter", ";;", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--delimiter=;", str(good)]) == 1  # wrong delim -> ragged
        assert json.loads(json.dumps(m.profile_path(str(good))[1]))["row_count"] == 2
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
