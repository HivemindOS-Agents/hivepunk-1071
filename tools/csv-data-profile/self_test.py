"""Self-test for csv_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import csv_data_profile as m

CLEAN = "name,note\nalpha,SecretValue123\nbeta,2\ngamma,3\n"


def main():
    p = m.profile_csv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["row_count"] == 3, p
    assert p["columns"] == ["name", "note"] and p["column_count"] == 2, p
    dumped = json.dumps(p)
    assert "SecretValue123" not in dumped and "alpha" not in dumped, p
    p = m.profile_csv_text("a,b\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["codes"] == [], p
    p = m.profile_csv_text(CLEAN.encode("utf-8"))
    assert p["ok"] is True and p["total_entries"] == 3, p
    p = m.profile_csv_text("name,note\r\nalpha,1\r\nbeta,2\r\ngamma,3\r\n")
    assert p["ok"] is True and p["total_entries"] == 3, p
    p = m.profile_csv_text('name,note\n"alpha\ncontinued",1\nbeta,2\ngamma,3\n')
    assert p["ok"] is True and p["total_entries"] == 3, p
    assert "continued" not in json.dumps(p), p
    p = m.profile_csv_text("name,note\n\nalpha,1\n\n")
    assert p["ok"] is True and p["total_entries"] == 1, p
    for text in ("", "  \n\n"):
        p = m.profile_csv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    p = m.profile_csv_text("a,b\n1\n")
    assert p["ok"] is False and p["findings"] == ["inconsistent column count"], p
    assert p["codes"] == p["findings"] and p["total_entries"] == 1, p
    p = m.profile_csv_text("a,a\n1,2\n")
    assert p["ok"] is False and p["findings"] == ["duplicate column: a"], p
    p = m.profile_csv_text("a,\n1,2\n")
    assert p["ok"] is False and p["findings"] == ["empty column name"], p
    p = m.profile_csv_text("a,b\n" + chr(0) + ",2\n")
    assert p["ok"] is False and p["findings"] == ["invalid CSV"], p
    p = m.profile_csv_text('a,b\n"unterminated,2')
    assert p["ok"] is False and p["findings"] == ["invalid CSV"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.csv"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.csv"
        bad.write_text("a,b\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 3 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.csv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.csv")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 3 and out["codes"] == [], out
        assert "SecretValue123" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
