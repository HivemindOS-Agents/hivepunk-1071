"""Self-test for tsv_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import tsv_file_profile as m

CLEAN = "name\tport\tnote\n" + "a,b\t8080\tx\n" + "short\t1\t\n"


def main():
    p = m.profile_tsv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["columns"] == ["name", "port", "note"] and p["keys"] == ["name", "port", "note"], p
    assert p["column_count"] == 3 and p["key_count"] == 3, p
    assert p["row_count"] == 2 and p["total_entries"] == 2 and p["total_cells"] == 6, p
    assert p["empty_cell_count"] == 1 and p["blank_rows"] == 0 and p["duplicate_columns"] == [], p
    # Comma is literal in TSV: 'a,b' is one cell; longest cell is 'short' (5).
    assert p["max_cell_length"] == len("short") and p["max_column_length"] == len("name"), p
    # Trailing tab preserves a final empty cell; quoting is literal.
    # Row '"x\t1\t' is 3 cells vs a 2-column header, so it is ragged.
    p = m.profile_tsv_text('a\tb\n"x\t1\t\n')
    assert p["ok"] is False and p["total_cells"] == 3 and p["empty_cell_count"] == 1, p
    assert p["findings"] == ["line 2: ragged row: expected 2 columns, got 3"], p
    # Header-only file is clean; blank lines skipped and counted.
    p = m.profile_tsv_text("\n\na\tb\n\n")
    assert p["ok"] is True and p["row_count"] == 0 and p["columns"] == ["a", "b"] and p["blank_rows"] == 3, p
    # Duplicate and empty header names flagged.
    p = m.profile_tsv_text("a\t\ta\n1\t2\t3\n")
    assert p["duplicate_columns"] == ["a"] and p["ok"] is False, p
    assert p["findings"] == ["line 1: empty header name: column 2",
                             "line 1: duplicate header: a"], p
    # Ragged rows flagged with line numbers; counts still reported.
    p = m.profile_tsv_text("a\tb\n1\n2\t3\t4\n")
    assert p["findings"] == ["line 2: ragged row: expected 2 columns, got 1",
                             "line 3: ragged row: expected 2 columns, got 3"], p
    assert p["row_count"] == 2 and p["total_cells"] == 4 and p["ok"] is False, p
    # Comma-only file is a single column, not three.
    p = m.profile_tsv_text("a,b,c\n1,2,3\n")
    assert p["ok"] is True and p["column_count"] == 1 and p["columns"] == ["a,b,c"], p
    # Empty / blank-only input.
    for text in ("", "  \n\t\n"):
        p = m.profile_tsv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["row_count"] == 0 and p["columns"] == [], p
    # BOM handled.
    p = m.profile_tsv_text(chr(0xfeff) + "a\tb\n1\t2\n")
    assert p["ok"] is True and p["columns"] == ["a", "b"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.tsv"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.tsv"
        bad.write_text("a\tb\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.tsv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.tsv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["row_count"] == 2 and out["columns"] == ["name", "port", "note"], out
        dumped = json.dumps(out)
        assert "8080" not in dumped and "short" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
