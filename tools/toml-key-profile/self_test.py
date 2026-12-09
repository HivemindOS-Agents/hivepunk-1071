"""Self-test for toml_key_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import toml_key_profile as m

CLEAN = 'title = "demo"\ncount = 3\nratio = 1.5\nflag = true\nwhen = 2026-01-02T03:04:05Z\nday = 2026-01-02\n\n[owner]\nname = "Ada"\ntags = ["a", "b"]\n'


def main():
    p = m.profile_toml_text(CLEAN)
    assert p["top_level_keys"] == ["count", "day", "flag", "owner", "ratio", "title", "when"], p
    assert p["paths"] == ["count", "day", "flag", "owner.name", "owner.tags", "ratio", "title", "when"], p
    assert p["types"] == {"count": "integer", "day": "date", "flag": "boolean", "owner.name": "string", "owner.tags": "array", "ratio": "number", "title": "string", "when": "datetime"}, p
    assert p["tables"] == ["owner"] and p["key_count"] == 8, p
    assert p["findings"] == [] and p["ok"] is True, p
    # Empty file and comments-only file.
    p = m.profile_toml_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["paths"] == [], p
    p = m.profile_toml_text("# only a comment\n")
    assert p["findings"] == ["no keys"] and p["ok"] is False, p
    # Nested and array-of-tables paths use the table name as prefix.
    p = m.profile_toml_text('[a.b]\nx = 1\n[[items]]\nid = 1\n[[items]]\nid = 2\n')
    assert "a.b.x" in p["paths"] and p["types"]["a.b.x"] == "integer", p
    assert p["types"]["items"] == "array" and p["ok"] is True, p
    # Empty table is a leaf object key.
    p = m.profile_toml_text("[empty]\n")
    assert p["paths"] == ["empty"] and p["types"] == {"empty": "object"} and p["tables"] == ["empty"], p
    assert p["ok"] is True, p
    # Invalid TOML is a finding, not a traceback.
    p = m.profile_toml_text("x = \n")
    assert p["ok"] is False and p["paths"] == [] and p["findings"][0].startswith("invalid TOML:"), p
    p = m.profile_toml_text("x = 1\nx = 2\n")
    assert p["ok"] is False and p["findings"][0].startswith("invalid TOML:"), p
    # BOM ignored.
    p = m.profile_toml_text("\ufeffx = 1\n")
    assert p["paths"] == ["x"] and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.toml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.toml"
        bad.write_text("x = \n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.toml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.toml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["key_count"] == 8 and out["types"]["owner.tags"] == "array", out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
