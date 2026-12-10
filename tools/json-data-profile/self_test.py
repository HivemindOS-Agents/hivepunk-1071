"""Self-test for json_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import json_data_profile as m

CLEAN = '{"name": "Alice", "score": 9, "tags": ["a", "bb"], "ok": true, "x": null}'


def main():
    p = m.profile_json_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["top_level_type"] == "object" and p["findings"] == [] and p["codes"] == [], p
    # nodes: root + Alice + 9 + list + a + bb + true + null = 8
    assert p["node_count"] == 8 and p["total_entries"] == 8, p
    assert p["key_count"] == 5 and p["object_count"] == 1 and p["array_count"] == 1, p
    assert p["string_count"] == 3 and p["number_count"] == 1, p
    assert p["boolean_count"] == 1 and p["null_count"] == 1, p
    assert p["max_depth"] == 3 and p["max_key_length"] == len("score"), p
    assert p["max_string_length"] == len("Alice"), p
    # Nested arrays / empty containers / scalars.
    p = m.profile_json_text('[[1, 2], [], {}]')
    assert p["top_level_type"] == "array" and p["array_count"] == 3 and p["object_count"] == 1, p
    assert p["number_count"] == 2 and p["max_depth"] == 3 and p["key_count"] == 0, p
    for text, typ, nodes in (("42", "number", 1), ('"hi"', "string", 1), ("true", "boolean", 1), ("null", "null", 1), ("[]", "array", 1), ("{}", "object", 1)):
        p = m.profile_json_text(text)
        assert p["ok"] is True and p["top_level_type"] == typ and p["node_count"] == nodes and p["max_depth"] == 1, p
    # Floats and negative / exponent numbers count as numbers.
    p = m.profile_json_text('[1.5, -2e3, 0]')
    assert p["number_count"] == 3 and p["node_count"] == 4, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_json_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["node_count"] == 0 and p["top_level_type"] == "", p
    # Invalid JSON: trailing comma, single quotes, bare word, truncated.
    for text in ('{"a":1,}', "{'a':1}", "not json", '{"a": [1,2}').
        p = m.profile_json_text(text)
        assert p["ok"] is False and p["kind"] == "empty", p
        assert len(p["findings"]) == 1 and p["findings"][0].startswith("invalid JSON"), p
        assert p["codes"] == p["findings"], p
    # BOM handled.
    p = m.profile_json_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["node_count"] == 8, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.json"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.json"
        secret.write_text('{"token_key_name": "SecretValue123"}', encoding="utf-8")
        bad = root / "bad.json"
        bad.write_text('{"a": }', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.json"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.json")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 8 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretValue123" not in dumped, dumped
        assert "token_key_name" not in dumped, dumped
        assert "Alice" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
