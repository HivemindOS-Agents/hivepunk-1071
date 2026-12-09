"""Self-test for properties_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import properties_profile as m

CLEAN = (
    "# comment\n"
    "! another comment\n"
    "host = example.invalid\n"
    "port: 8080\n"
    "secret_note=do-not-leak-value\n"
    "empty=\n"
    "spaced value here\n"
    "greeting = hello \\u0020world\n"
)


def main():
    p = m.profile_properties_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["host", "port", "secret_note", "empty", "spaced", "greeting"], p
    assert p["key_count"] == 6 and p["total_entries"] == 6, p
    assert p["empty_value_count"] == 1, p
    assert p["max_key_length"] == len("secret_note"), p
    assert p["max_value_length"] == len("do-not-leak-value"), p
    # Continuation joins next line (leading whitespace stripped).
    p = m.profile_properties_text("long = abc\\\n    defg\nshort = x\n")
    assert p["ok"] is True and p["total_entries"] == 2 and p["max_value_length"] == 7, p
    # Escaped separator/space in key; tab escape in value.
    p = m.profile_properties_text("a\\ b = x\\ty\n")
    assert p["keys"] == ["a b"] and p["max_value_length"] == 3, p
    # Key with no separator has empty value, not a finding.
    p = m.profile_properties_text("lonely\n")
    assert p["ok"] is True and p["total_entries"] == 1 and p["empty_value_count"] == 1, p
    # Duplicate keys: distinct keys once, entries count both, one finding.
    p = m.profile_properties_text("a=1\nb=2\na=3\n")
    assert p["keys"] == ["a", "b"] and p["total_entries"] == 3, p
    assert p["duplicate_keys"] == ["a"] and p["ok"] is False, p
    assert p["findings"] == ["duplicate key: a"], p
    # Empty key is a finding and not counted as an entry.
    p = m.profile_properties_text("=value\nok=1\n")
    assert p["total_entries"] == 1 and p["findings"] == ["line 1: empty key"], p
    # Dangling continuation at EOF.
    p = m.profile_properties_text("a = abc\\")
    assert p["ok"] is False and len(p["findings"]) == 1 and "dangling" in p["findings"][0], p
    # BOM handled; comment-only document is clean with zero entries.
    p = m.profile_properties_text(chr(0xfeff) + "# only\n")
    assert p["ok"] is True and p["total_entries"] == 0 and p["keys"] == [], p
    # Empty / blank-only.
    for text in ("", "  \n\t \n"):
        p = m.profile_properties_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.properties"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.properties"; bad.write_text("a=1\na=2\n", encoding="utf-8")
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
        assert out["total_entries"] == 6 and out["key_count"] == 6, out
        dumped = json.dumps(out)
        assert "do-not-leak-value" not in dumped and "example.invalid" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
