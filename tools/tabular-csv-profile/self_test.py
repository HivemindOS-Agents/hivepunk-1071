"""Self-test for csv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import csv_profile as m

CLEAN = "name,age,city\nAda,36,Paris\nBob,,London\n\"Cara, C\",29,Rome\n"


def main():
    p = m.profile_csv_text(CLEAN)
    assert p["header"] == ["name", "age", "city"] and p["column_count"] == 3, p
    assert p["row_count"] == 3 and p["blank_lines"] == 0 and p["ragged_lines"] == [], p
    assert p["empty_cell_counts"] == {"name": 0, "age": 1, "city": 0}, p
    assert p["findings"] == [] and p["ok"] is True, p
    # Blank lines counted, not rows; BOM/CRLF handled.
    p = m.profile_csv_text("\ufeffa,b\r\n\r\n1,2\r\n3,4\r\n")
    assert p["blank_lines"] == 1 and p["row_count"] == 2 and p["ok"] is True, p
    # Empty file.
    p = m.profile_csv_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["row_count"] == 0, p
    assert p["header"] == [] and p["column_count"] == 0, p
    # Header only is clean.
    p = m.profile_csv_text("a,b\n")
    assert p["row_count"] == 0 and p["ok"] is True and p["empty_cell_counts"] == {"a": 0, "b": 0}, p
    # Ragged rows, duplicate and empty headers, exact lines/order.
    # Row3 is 3 fields ("3,,y") so it is ragged line 4; "3,,y,z" would be 4 fields and not ragged.
    p = m.profile_csv_text("id,name,id,\n1,Ada,x,extra\n2,Bob\n3,,y\n")
    assert p["findings"] == ["empty header at column 4", "duplicate header: id",
        "line 3: expected 4 fields, got 2", "line 4: expected 4 fields, got 3"], p
    assert p["ragged_lines"] == [3, 4] and p["row_count"] == 3 and p["ok"] is False, p
    assert p["empty_cell_counts"]["name"] == 1, p
    # Short row: missing trailing cells count as empty.
    p = m.profile_csv_text("a,b,c\n1\n")
    assert p["empty_cell_counts"] == {"a": 0, "b": 1, "c": 1}, p
    # Tab delimiter via helper and via \\t escape.
    p = m.profile_tsv_text("a\tb\n1\t2\n")
    assert p["header"] == ["a", "b"] and p["row_count"] == 1 and p["ok"] is True, p
    p = m.profile_csv_text("a;b\n1;2;3\n", delimiter=";")
    assert p["ragged_lines"] == [2] and p["ok"] is False, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.csv"
        bad.write_text("a,b\n1\n", encoding="utf-8")
        tsv = root / "data.tsv"
        tsv.write_text("a\tb\n1\t2\n", encoding="utf-8")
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
        assert m.main(["--delimiter", "\\t", str(tsv)]) == 0
        assert m.main(["--delimiter=\\t", "--format=json", str(tsv)]) == 0
        assert m.main(["--delimiter", "ab", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["row_count"] == 3 and out["empty_cell_counts"]["age"] == 1, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
