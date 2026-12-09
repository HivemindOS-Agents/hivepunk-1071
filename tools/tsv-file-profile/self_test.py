"""Self-test for tsv_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import tsv_profile as m

T = chr(9)
CLEAN = T.join(["name", "count", "note"]) + "\n" + T.join(["Ada", "2", "x"]) + "\n" + T.join(["Bob", "3", ""]) + "\n"


def main():
    p = m.profile_tsv_text(CLEAN)
    assert p["kind"] == "table" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["name", "count", "note"] and p["key_count"] == 3, p
    assert p["total_entries"] == 2 and p["line_count"] == 3, p
    assert p["blank_line_count"] == 0 and p["ragged_line_count"] == 0, p
    assert p["min_cells"] == 3 and p["max_cells"] == 3, p
    assert p["empty_cell_count"] == 1 and p["empty_header_cell_count"] == 0, p
    # BOM, CRLF, and a blank line in the middle.
    text = chr(0xfeff) + T.join(["a", "b"]) + "\r\n\r\n" + T.join(["1", "2"]) + "\r\n"
    p = m.profile_tsv_text(text)
    assert p["ok"] is True and p["total_entries"] == 1 and p["blank_line_count"] == 1, p
    assert p["keys"] == ["a", "b"], p
    # A single-column file has width 1 everywhere.
    p = m.profile_tsv_text("only\nvalue\nother\n")
    assert p["ok"] is True and p["key_count"] == 1 and p["total_entries"] == 2, p
    assert p["min_cells"] == 1 and p["max_cells"] == 1, p
    # Empty and blank-only files.
    for text in ("", "  \n\n", "\n"):
        p = m.profile_tsv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["keys"] == [], p
    assert m.profile_tsv_text("")["blank_line_count"] == 0
    assert m.profile_tsv_text("")["line_count"] == 0
    # Header-only file is clean with zero entries.
    p = m.profile_tsv_text("a" + T + "b\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["min_cells"] == 0 and p["max_cells"] == 0, p
    # Ragged rows: findings in line order, neighbours still counted.
    p = m.profile_tsv_text("a" + T + "b\n1\n1" + T + "2" + T + "3\n4" + T + "5\n")
    assert p["total_entries"] == 3 and p["ragged_line_count"] == 2 and p["ok"] is False, p
    assert p["findings"] == ["line 2: expected 2 cells, found 1", "line 3: expected 2 cells, found 3"], p
    assert p["min_cells"] == 1 and p["max_cells"] == 3, p
    # Duplicate header cells: listed once, rows still counted.
    p = m.profile_tsv_text(T.join(["a", "b", "a", "a"]) + "\n1" + T + "2" + T + "3" + T + "4\n")
    assert p["findings"] == ["duplicate header: a"] and p["ok"] is False, p
    assert p["total_entries"] == 1 and p["key_count"] == 4, p
    # Empty header cell is counted, not a finding.
    p = m.profile_tsv_text(T.join(["a", ""]) + "\n1" + T + "2\n")
    assert p["ok"] is True and p["empty_header_cell_count"] == 1, p
    # Trailing tab in a data row is an extra empty cell (ragged + empty).
    p = m.profile_tsv_text("a" + T + "b\n1" + T + "\n")
    assert p["ok"] is True and p["empty_cell_count"] == 1, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.tsv"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.tsv"
        bad.write_text("a" + T + "b\n1\n", encoding="utf-8")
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
        assert out["total_entries"] == 2 and out["keys"] == ["name", "count", "note"], out
        dumped = json.dumps(out)
        assert "Ada" not in dumped and "Bob" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
