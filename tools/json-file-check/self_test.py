"""Self-test for json_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import json_profile as m

CLEAN = '{"name": "Ada", "tags": ["x", "y"], "count": 2, "ok": true, "nested": {"a": null}}'


def main():
    p = m.profile_json_text(CLEAN)
    assert p["kind"] == "object" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["name", "tags", "count", "ok", "nested"], p
    assert p["key_count"] == 5 and p["total_entries"] == 5, p
    assert p["node_count"] == 9 and p["max_depth"] == 3, p
    assert p["type_counts"] == {"object": 2, "array": 1, "string": 3, "number": 1, "boolean": 1, "null": 1}, p
    assert p["array_count"] == 1 and p["max_array_length"] == 2, p
    assert p["max_string_length"] == 3 and p["empty_string_count"] == 0, p
    assert p["empty_container_count"] == 0, p
    # BOM and surrounding whitespace handled.
    p = m.profile_json_text("\ufeff  [1, 2]  \n")
    assert p["ok"] is True and p["kind"] == "array" and p["total_entries"] == 2, p
    # Array root with nested array; bool is boolean, not number.
    p = m.profile_json_text('[1, "two", [true]]')
    assert p["kind"] == "array" and p["total_entries"] == 3 and p["max_depth"] == 3, p
    assert p["type_counts"] == {"object": 0, "array": 2, "string": 1, "number": 1, "boolean": 1, "null": 0}, p
    assert p["max_array_length"] == 3 and p["max_string_length"] == 3, p
    # Scalar roots: zero entries/keys, depth 1.
    p = m.profile_json_text('"hello"')
    assert p["kind"] == "string" and p["total_entries"] == 0 and p["key_count"] == 0 and p["max_depth"] == 1 and p["max_string_length"] == 5 and p["ok"] is True, p
    p = m.profile_json_text("null")
    assert p["kind"] == "null" and p["type_counts"]["null"] == 1 and p["ok"] is True, p
    p = m.profile_json_text("3.5")
    assert p["kind"] == "number" and p["ok"] is True, p
    # Empty containers and empty strings are counted, not findings.
    p = m.profile_json_text('{"a": [], "b": {}, "c": ""}')
    assert p["empty_container_count"] == 2 and p["empty_string_count"] == 1 and p["ok"] is True, p
    assert p["max_depth"] == 2 and p["max_array_length"] == 0, p
    # Empty and whitespace-only files.
    for text in ("", "  \n\t "):
        p = m.profile_json_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0 and p["node_count"] == 0, p
    # Invalid JSON: one finding naming line/column, no traceback-shaped profile.
    p = m.profile_json_text('{"a": }')
    assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
    assert p["findings"][0].startswith("invalid json: ") and "line 1 column" in p["findings"][0], p
    p = m.profile_json_text('{"a": 1}\n{"b": 2}')
    assert p["kind"] == "invalid" and p["findings"][0].startswith("invalid json: "), p
    # Duplicate keys at top level and nested; keys listed once, last value wins for counting walk.
    p = m.profile_json_text('{"a": 1, "a": 2, "b": 3}')
    assert p["findings"] == ["duplicate key: a"] and p["ok"] is False, p
    assert p["keys"] == ["a", "b"] and p["total_entries"] == 2, p
    p = m.profile_json_text('{"x": {"y": 1, "y": 2}}')
    assert p["findings"] == ["duplicate key: y"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.json"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.json"
        bad.write_text('{"a": 1, "a": 2}', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.json"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.json")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 5 and out["keys"][0] == "name", out
        # String values must not leak into the profile.
        dumped = json.dumps(out)
        assert "Ada" not in dumped and '"x"' not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
