"""Self-test for csv_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import csv_file_profile as m

CLEAN = (
    "host,port,secret_note\n"
    "example.invalid,8080,do-not-leak-value\n"
    "\"a,b\",9090,\"line1\nline2\"\n"
    "x,,\n"
)


def main():
    p = m.profile_csv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["host", "port", "secret_note"] and p["key_count"] == 3, p
    assert p["column_count"] == 3 and p["total_entries"] == 3, p
    assert p["empty_cell_count"] == 2 and p["ragged_rows"] == [], p
    assert p["max_header_length"] == len("secret_note"), p
    # Longest cell is 'do-not-leak-value' (17); quoted newline cell is 11.
    assert p["max_cell_length"] == len("do-not-leak-value"), p
    assert p["delimiter"] == ",", p
    # Tab-delimited when header has tabs and no comma.
    p = m.profile_csv_text("a\tb\tc\n1\t2\t3\n4\t5\t6\n")
    assert p["ok"] is True and p["delimiter"] == chr(9) and p["total_entries"] == 2, p
    assert p["keys"] == ["a", "b", "c"], p
    # Header-only file is clean with zero rows; BOM handled; blank lines ignored.
    p = m.profile_csv_text(chr(0xfeff) + "a,b\n\n\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["column_count"] == 2, p
    # CRLF line endings.
    p = m.profile_csv_text("a,b\r\n1,2\r\n")
    assert p["ok"] is True and p["total_entries"] == 1 and p["max_cell_length"] == 1, p
    # Duplicate and empty headers are findings; distinct key_count excludes dupes/empty repeats as set.
    p = m.profile_csv_text("a,b,a,\n1,2,3,4\n")
    assert p["duplicate_headers"] == ["a"] and p["empty_header_count"] == 1, p
    assert p["findings"] == ["empty header at column 4", "duplicate header: a"], p
    assert p["ok"] is False and p["total_entries"] == 1, p
    # Ragged rows: line numbers, both short and long rows flagged, counts still given.
    p = m.profile_csv_text("a,b,c\n1,2\n1,2,3,4\n1,2,3\n")
    assert p["ragged_rows"] == [2, 3] and p["total_entries"] == 3, p
    assert p["findings"] == ["line 2: ragged row (expected 3 cells, got 2)", "line 3: ragged row (expected 3 cells, got 4)"], p
    # Empty and blank-only.
    for text in ("", "  \n\t \n", "\n\n"):
        p = m.profile_csv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["keys"] == [], p
    # Invalid quoting (strict): one finding, kind invalid, no traceback.
    p = m.profile_csv_text('a,b\n"unclosed,2\n')
    assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
    assert p["findings"][0].startswith("invalid csv: "), p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"; good.write_text(CLEAN, encoding="utf-8", newline="")
        bad = root / "bad.csv"; bad.write_text("a,b\n1\n", encoding="utf-8", newline="")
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
        assert out["total_entries"] == 3 and out["column_count"] == 3, out
        dumped = json.dumps(out)
        assert "do-not-leak-value" not in dumped and "example.invalid" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
