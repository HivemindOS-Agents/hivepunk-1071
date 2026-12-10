"""Self-test for tsv_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import tsv_data_profile as m

CLEAN = "name\tscore\tnote\nAlice\t9\tok\nBob\t10\t\n"


def main():
    p = m.profile_tsv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["row_count"] == 3 and p["data_row_count"] == 2, p
    assert p["total_entries"] == 2 and p["column_count"] == 3, p
    assert p["max_columns"] == 3 and p["min_columns"] == 3, p
    assert p["ragged_row_count"] == 0 and p["empty_field_count"] == 1, p
    assert p["max_field_length"] == 5, p
    # Unlike CSV, commas are ordinary characters in TSV.
    p = m.profile_tsv_text("a,b\tc\n1,2\t3\n")
    assert p["ok"] is True and p["column_count"] == 2, p
    assert p["data_row_count"] == 1 and p["max_field_length"] == 3, p
    # Quoted field may contain a tab.
    p = m.profile_tsv_text('h1\th2\n"x\ty"\tz\n')
    assert p["ok"] is True and p["column_count"] == 2, p
    assert p["data_row_count"] == 1 and p["max_field_length"] == 3, p
    # Header only: zero data rows, still a document.
    p = m.profile_tsv_text("a\tb\tc\n")
    assert p["ok"] is True and p["row_count"] == 1 and p["data_row_count"] == 0, p
    assert p["total_entries"] == 0 and p["column_count"] == 3, p
    # Single column.
    p = m.profile_tsv_text("h\n1\n22\n")
    assert p["ok"] is True and p["column_count"] == 1, p
    assert p["data_row_count"] == 2 and p["max_field_length"] == 2, p
    # CRLF line endings.
    p = m.profile_tsv_text("a\tb\r\n1\t2\r\n")
    assert p["ok"] is True and p["data_row_count"] == 1, p
    # Blank lines are skipped, not counted as ragged rows.
    p = m.profile_tsv_text("a\tb\n\n1\t2\n\n")
    assert p["ok"] is True and p["data_row_count"] == 1 and p["row_count"] == 2, p
    # Ragged rows reported with original line numbers.
    p = m.profile_tsv_text("a\tb\n1\n2\t3\t4\n5\t6\n")
    assert p["ok"] is False and p["ragged_row_count"] == 2, p
    assert p["findings"] == ["ragged row at line 2: expected 2 columns, got 1", "ragged row at line 3: expected 2 columns, got 3"], p
    assert p["codes"] == p["findings"], p
    assert p["max_columns"] == 3 and p["min_columns"] == 1, p
    # Empty fields counted, including an all-empty row of tabs.
    p = m.profile_tsv_text("a\tb\n\t\n1\t2\n")
    assert p["ok"] is True and p["empty_field_count"] == 2, p
    # Empty / blank-only input.
    for text in ("", "  \n\n", "\n\n\n"):
        p = m.profile_tsv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["row_count"] == 0, p
    # Invalid TSV: NUL byte rejected by strict csv parser.
    p = m.profile_tsv_text("a\tb\n1\x00\t2\n")
    assert p["ok"] is False and p["kind"] == "empty", p
    assert len(p["findings"]) == 1 and p["findings"][0].startswith("invalid TSV"), p
    assert p["codes"] == p["findings"], p
    # BOM handled.
    p = m.profile_tsv_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["data_row_count"] == 2, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.tsv"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.tsv"
        secret.write_text("token\tnote\nSecretValue123\tx\n", encoding="utf-8")
        bad = root / "bad.tsv"
        bad.write_text("a\tb\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.tsv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.tsv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 2 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretValue123" not in dumped, dumped
        assert "token" not in dumped, dumped
        assert "Alice" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
