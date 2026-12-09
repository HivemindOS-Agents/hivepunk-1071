"""Self-test for env_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import env_profile as m

CLEAN = (
    "# comment\n"
    "HOST=example.invalid\n"
    "PORT = 8080\n"
    "export SECRET_NOTE=do-not-leak-value\n"
    "EMPTY=\n"
    "QUOTED=\"a\\tb\"\n"
    "SINGLE='x y'\n"
    "TRAIL=val # trailing comment\n"
)


def main():
    p = m.profile_env_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["HOST", "PORT", "SECRET_NOTE", "EMPTY", "QUOTED", "SINGLE", "TRAIL"], p
    assert p["key_count"] == 7 and p["total_entries"] == 7, p
    assert p["empty_value_count"] == 1 and p["duplicate_keys"] == [], p
    assert p["max_key_length"] == len("SECRET_NOTE"), p
    assert p["max_value_length"] == len("do-not-leak-value"), p
    # Double-quoted escape decoded: a<TAB>b is 3 chars; single-quoted kept literally.
    p = m.profile_env_text('A="x\\ny"\nB=\'p\\nq\'\n')
    assert p["ok"] is True and p["max_value_length"] == 4, p
    # Duplicate keys: distinct keys once, entries count both.
    p = m.profile_env_text("A=1\nB=2\nA=3\n")
    assert p["keys"] == ["A", "B"] and p["total_entries"] == 3, p
    assert p["duplicate_keys"] == ["A"] and p["findings"] == ["duplicate key: A"], p
    assert p["ok"] is False, p
    # Malformed line (no '=') and empty key are findings, not entries.
    p = m.profile_env_text("NOEQUALS\n=value\nOK=1\n")
    assert p["total_entries"] == 1, p
    assert p["findings"] == ["line 1: malformed line (no '=')", "line 2: empty key"], p
    # Invalid key (leading digit / hyphen) is a finding but still an entry.
    p = m.profile_env_text("1BAD=x\nOK-1=y\n")
    assert p["invalid_keys"] == ["1BAD", "OK-1"] and p["total_entries"] == 2, p
    assert p["findings"] == ["line 1: invalid key: 1BAD", "line 2: invalid key: OK-1"], p
    # Unterminated quote.
    p = m.profile_env_text('A="unclosed\n')
    assert p["findings"] == ["line 1: unterminated quoted value"] and p["total_entries"] == 1, p
    # BOM handled; comment-only document is clean with zero entries.
    p = m.profile_env_text(chr(0xfeff) + "# only\n\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["keys"] == [], p
    # Empty / blank-only.
    for text in ("", "  \n\t \n"):
        p = m.profile_env_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.env"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.env"; bad.write_text("A=1\nA=2\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.env"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.env")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 7 and out["key_count"] == 7, out
        dumped = json.dumps(out)
        assert "do-not-leak-value" not in dumped and "example.invalid" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
