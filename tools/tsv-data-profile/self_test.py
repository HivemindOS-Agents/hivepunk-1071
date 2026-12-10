"""Self-test for tsv_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import tsv_data_profile as m

CLEAN = "name\tnote\nalpha\tSecretValue123\nbeta\t2\ngamma\t3\n"


def main():
    p = m.profile_tsv_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["row_count"] == 3, p
    assert p["columns"] == ["name", "note"] and p["column_count"] == 2, p
    dumped = json.dumps(p)
    assert "SecretValue123" not in dumped and "alpha" not in dumped, p
    p = m.profile_tsv_text("a\tb\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["codes"] == [], p
    p = m.profile_tsv_text(CLEAN.encode("utf-8"))
    assert p["ok"] is True and p["total_entries"] == 3 and p["codes"] == [], p
    p = m.profile_tsv_text("name\tnote\r\nalpha\t1\r\nbeta\t2\r\ngamma\t3\r\n")
    assert p["ok"] is True and p["total_entries"] == 3, p
    p = m.profile_tsv_text('name\tnote\n"alpha\ncontinued"\t1\nbeta\t2\ngamma\t3\n')
    assert p["ok"] is True and p["total_entries"] == 3, p
    assert "continued" not in json.dumps(p), p
    p = m.profile_tsv_text("name\tnote\n\nalpha\t1\n\n")
    assert p["ok"] is True and p["total_entries"] == 1, p
    # A comma-separated line is one field here, not two columns.
    p = m.profile_tsv_text("a,b\n1,2\n")
    assert p["ok"] is True and p["column_count"] == 1 and p["total_entries"] == 1, p
    for text in ("", "  \n\n"):
        p = m.profile_tsv_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    p = m.profile_tsv_text("a\tb\n1\n")
    assert p["ok"] is False and p["findings"] == ["inconsistent column count"], p
    assert p["codes"] == p["findings"] and p["total_entries"] == 1, p
    p = m.profile_tsv_text("a\tb\t3\n1\t2\n")
    assert p["ok"] is False and p["findings"] == ["inconsistent column count"], p
    p = m.profile_tsv_text("a\ta\n1\t2\n")
    assert p["ok"] is False and p["findings"] == ["duplicate column: a"], p
    p = m.profile_tsv_text("a\t\n1\t2\n")
    assert p["ok"] is False and p["findings"] == ["empty column name"], p
    p = m.profile_tsv_text("a\tb\n" + chr(0) + "\t2\n")
    assert p["ok"] is False and p["findings"] == ["invalid TSV"], p
    p = m.profile_tsv_text('a\tb\n"unterminated\t2')
    assert p["ok"] is False and p["findings"] == ["invalid TSV"], p
    p = m.profile_tsv_text(b"a\tb\n\xff\t2\n")
    assert p["ok"] is False and p["findings"] == ["invalid TSV"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.tsv"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.tsv"
        bad.write_text("a\tb\n1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 3 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.tsv"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.tsv")]) == 1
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
