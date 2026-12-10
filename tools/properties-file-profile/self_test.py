"""Self-test for properties_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import properties_file_profile as m

CLEAN = "# comment\n! also a comment\n host = localhost \nport:8080\ndebug=true\nempty=\n"
BS = chr(92)


def main():
    p = m.profile_properties_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["host", "port", "debug", "empty"] and p["key_count"] == 4, p
    assert p["total_entries"] == 4 and p["entry_count"] == 4, p
    assert p["comment_lines"] == 2 and p["blank_lines"] == 0 and p["duplicate_keys"] == [], p
    assert p["total_value_chars"] == len("localhost") + 4 + 4, p
    assert p["max_key_length"] == 5 and p["max_value_length"] == len("localhost"), p
    # Whitespace separator and blank lines.
    p = m.profile_properties_text("\nmode fast\nother\tvalue\n")
    assert p["ok"] is True and p["keys"] == ["mode", "other"] and p["blank_lines"] == 1, p
    assert p["total_value_chars"] == 4 + 5, p
    # Backslash continuation joins the next line, leading space stripped.
    p = m.profile_properties_text("long=abc" + BS + "\n  def\nnext=1\n")
    assert p["ok"] is True and p["total_entries"] == 2 and p["keys"] == ["long", "next"], p
    assert p["total_value_chars"] == len("abcdef") + 1 and p["max_value_length"] == 6, p
    # Duplicate, empty key and missing separator, in line order.
    p = m.profile_properties_text("a=1\na=2\n=orphan\nlonely\n")
    assert p["findings"] == ["line 2: duplicate key: a", "line 3: empty key",
                             "line 4: missing separator: lonely"], p
    assert p["ok"] is False and p["total_entries"] == 4 and p["key_count"] == 2, p
    assert p["keys"] == ["a", "lonely"] and p["duplicate_keys"] == ["a"], p
    # Only the first '=' or ':' separates; later ones stay in the value.
    p = m.profile_properties_text("url=http://x:9/y\n")
    assert p["ok"] is True and p["max_value_length"] == len("http://x:9/y"), p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_properties_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["keys"] == [], p
    # BOM handled.
    p = m.profile_properties_text(chr(0xfeff) + "a=1\n")
    assert p["ok"] is True and p["keys"] == ["a"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.properties"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.properties"
        bad.write_text("a=SecretValue\na=2\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.properties"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.properties")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 4 and out["keys"] == ["host", "port", "debug", "empty"], out
        dumped = json.dumps(m.profile_path(str(bad))[1])
        assert "SecretValue" not in dumped and "localhost" not in json.dumps(out), dumped
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
