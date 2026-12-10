"""Self-test for csv_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import csv_data_profile as m

CLEAN = "name,score,note\nAlice,9,ok\nBob,10,\n"


def main():
    p = m.profile_csv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["row_count"] == 3 and p["data_row_count"] == 2, p
    assert p["total_entries"] == 2 and p["column_count"] == 3, p
    assert p["max_columns"] == 3 and p["min_columns"] == 3, p
    assert p["ragged_row_count"] == 0 and p["empty_field_count"] == 1, p
    assert p["max_field_length"] == 5, p
    assert p["duplicate_header_count"] == 0 and p["empty_header_count"] == 0, p
    p = m.profile_csv_text('h1,h2\n"x,y",z\n')
    assert p["ok"] is True and p["column_count"] == 2, p
    assert p["data_row_count"] == 1 and p["max_field_length"] == 3, p
    p = m.profile_csv_text('h1,h2\n"x\ny",z\n')
    assert p["ok"] is True and p["column_count"] == 2, p
    assert p["data_row_count"] == 1 and p["max_field_length"] == 3, p
    p = m.profile_csv_text("a,b,c\n")
    assert p["ok"] is True and p["row_count"] == 1 and p["data_row_count"] == 0, p
    assert p["total_entries"] == 0 and p["column_count"] == 3, p
    p = m.profile_csv_text("h\n1\n22\n")
    assert p["ok"] is True and p["column_count"] == 1, p
    assert p["data_row_count"] == 2 and p["max_field_length"] == 2, p
    p = m.profile_csv_text("a,b\r\n1,2\r\n")
    assert p["ok"] is True and p["data_row_count"] == 1, p
    p = m.profile_csv_text("a,b\n\n1,2\n\n")
    assert p["ok"] is True and p["data_row_count"] == 1 and p["row_count"] == 2, p
    p = m.profile_csv_text("a,b\n1\n2,3,4\n5,6\n")
    assert p["ok"] is False and p["ragged_row_count"] == 2, p
    assert p["findings"] == ["ragged row at line 2: expected 2 columns, got 1", "ragged row at line 3: expected 2 columns, got 3"], p
    assert p["codes"] == p["findings"], p
    assert p["max_columns"] == 3 and p["min_columns"] == 1, p
    p = m.profile_csv_text("a,b\n,\n1,2\n")
    assert p["ok"] is True and p["empty_field_count"] == 2, p
    p = m.profile_csv_text("a,a,,b\n1,2,3,4\n")
    assert p["ok"] is True and p["duplicate_header_count"] == 1, p
    assert p["empty_header_count"] == 1, p
    for text in ("", "  \n\n", "\n\n\n"):
        p = m.profile_csv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["row_count"] == 0, p
        assert p["codes"] == p["findings"], p
    p = m.profile_csv_text("a,b\n1\x00,2\n")
    assert p["ok"] is False and p["kind"] == "empty", p
    assert len(p["findings"]) == 1 and p["findings"][0].startswith("invalid CSV"), p
    assert p["codes"] == p["findings"], p
    p = m.profile_csv_text('a,b\n"unclosed,2\n')
    assert p["ok"] is False and p["findings"][0].startswith("invalid CSV"), p
    p = m.profile_csv_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["data_row_count"] == 2, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.csv"
        secret.write_text("token,note\nSecretValue123,x\n", encoding="utf-8")
        bad = root / "bad.csv"
        bad.write_text("a,b\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.csv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.csv")]) == 1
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
