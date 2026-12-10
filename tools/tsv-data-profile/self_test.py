"""Self-test for tsv_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import tsv_data_profile as m

TAB = chr(9)
CLEAN = TAB.join(["name", "city", "score"]) + "\n" + TAB.join(["alice", "paris", "9"]) + "\n" + TAB.join(["bob", "london", "7"]) + "\n"


def main():
    p = m.profile_tsv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["headers"] == ["name", "city", "score"] and p["column_count"] == 3, p
    assert p["row_count"] == 2 and p["total_entries"] == 2, p
    assert p["blank_rows"] == 0, p
    assert p["max_cell_length"] == len("london"), p
    expected_chars = len("namecityscore") + (5 + 5 + 1) + (3 + 6 + 1)
    assert p["total_cell_chars"] == expected_chars, p
    # A comma inside a cell does not split a TSV field.
    p = m.profile_tsv_text("name" + TAB + "note\nalice\"hi, there\"\n".replace("alice\"", "alice" + TAB + "\"") )
    assert p["ok"] is True and p["total_entries"] == 1 and p["column_count"] == 2, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_tsv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["headers"] == [], p
    # Duplicate and empty headers, in column order.
    p = m.profile_tsv_text(TAB.join(["a", "b", "a", ""]) + "\n" + TAB.join(["1", "2", "3", "4"]) + "\n")
    assert p["findings"] == ["line 1: duplicate header: a", "line 1: empty header at column 4"], p
    assert p["ok"] is False and p["total_entries"] == 1, p
    # Ragged row (too few and too many cells) and blank row.
    p = m.profile_tsv_text("a" + TAB + "b\n1\n\n1" + TAB + "2" + TAB + "3\n")
    assert p["findings"] == ["line 2: ragged row: 1 cells, expected 2",
                             "line 3: blank row",
                             "line 4: ragged row: 3 cells, expected 2"], p
    assert p["blank_rows"] == 1 and p["total_entries"] == 2 and p["ok"] is False, p
    # Header only, no data rows: clean.
    p = m.profile_tsv_text("a" + TAB + "b\n")
    assert p["ok"] is True and p["total_entries"] == 0, p
    # BOM handled.
    p = m.profile_tsv_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["headers"][0] == "name", p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.tsv"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.tsv"
        secret.write_text("name" + TAB + "note\nalice" + TAB + "SecretCellValue\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.tsv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(root / "nope.tsv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 2 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretCellValue" not in dumped, dumped
        assert "alice" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
