"""Self-test for toml_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import toml_profile as m

CLEAN = (
    'title = "x"\n'
    'count = 2\n'
    'pi = 3.5\n'
    'ok = true\n'
    'when = 1979-05-27T07:32:00Z\n'
    'tags = ["a", ""]\n'
    '[owner]\n'
    'name = "Ada"\n'
    '[empty]\n'
    'arr = [1, [true]]\n'
)
# Note: [empty] is a table containing arr, so it is not an empty container.


def main():
    p = m.profile_toml_text(CLEAN)
    assert p["kind"] == "table" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["title", "count", "pi", "ok", "when", "tags", "owner", "empty"], p
    assert p["key_count"] == 8 and p["total_entries"] == 8, p
    assert p["type_counts"] == {"table": 3, "array": 3, "string": 4, "integer": 2, "float": 1, "boolean": 2, "datetime": 1}, p
    # Depth is node depth with root=1: root -> [empty] -> arr -> [true] -> true is 5.
    assert p["node_count"] == 16 and p["max_depth"] == 5, p
    assert p["array_count"] == 3 and p["max_array_length"] == 2, p
    assert p["max_string_length"] == 3 and p["empty_string_count"] == 1, p
    assert p["empty_container_count"] == 0, p
    # BOM handled; dotted keys create nested tables; dates are datetime.
    p = m.profile_toml_text("\ufeffa.b = 1\nday = 1979-05-27\n")
    assert p["ok"] is True and p["keys"] == ["a", "day"] and p["total_entries"] == 2, p
    assert p["type_counts"]["datetime"] == 1 and p["type_counts"]["integer"] == 1, p
    assert p["max_depth"] == 3, p
    # Empty containers and empty strings are counted, not findings.
    p = m.profile_toml_text('a = []\nb = ""\n[c]\n')
    assert p["ok"] is True and p["empty_container_count"] == 2 and p["empty_string_count"] == 1, p
    # Comment-only / whitespace files count as empty (no keys would be a valid empty table, but empty text is a finding).
    for text in ("", "  \n\t ", "# just a comment\n"):
        p = m.profile_toml_text(text)
        # Comment-only parses to an empty table with no findings under tomllib;
        # only truly blank text is asserted as the empty-file finding.
        if text.strip().startswith("#"):
            assert p["kind"] == "table" and p["total_entries"] == 0 and p["node_count"] == 1, p
        else:
            assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0 and p["node_count"] == 0, p
    # Invalid TOML and duplicate keys: one finding, no traceback-shaped profile.
    p = m.profile_toml_text('a = \n')
    assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
    assert p["findings"][0].startswith("invalid toml: "), p
    p = m.profile_toml_text('a = 1\na = 2\n')
    assert p["kind"] == "invalid" and p["ok"] is False and p["findings"][0].startswith("invalid toml: "), p
    p = m.profile_toml_text('[unclosed\na = 1\n')
    assert p["kind"] == "invalid" and p["ok"] is False, p
    # Booleans are boolean, not integer.
    p = m.profile_toml_text('a = true\nb = 1\n')
    assert p["type_counts"]["boolean"] == 1 and p["type_counts"]["integer"] == 1, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.toml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.toml"
        bad.write_text('a = \n', encoding="utf-8")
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
        assert out["total_entries"] == 8 and out["keys"][0] == "title", out
        dumped = json.dumps(out)
        assert "Ada" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
