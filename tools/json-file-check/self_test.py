"""Self-test for json_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import json_file_profile as m

CLEAN = (
    '{"host": "example.invalid", "port": 8080, "tags": ["a", "b"],'
    ' "nested": {"secret_note": "do-not-leak-value",'
    ' "enabled": true, "missing": null}, "ratio": 1.5}'
)


def main():
    p = m.profile_json_text(CLEAN)
    assert p["kind"] == "document" and p["value_type"] == "object" and p["ok"] is True and p["findings"] == [], p
    assert p["node_count"] == 11 and p["total_entries"] == 10, p
    assert p["object_count"] == 2 and p["array_count"] == 1, p
    assert p["string_count"] == 4 and p["number_count"] == 2, p
    assert p["boolean_count"] == 1 and p["null_count"] == 1, p
    assert p["keys"] == ["host", "port", "tags", "nested", "secret_note", "enabled", "missing", "ratio"], p
    assert p["key_count"] == 8 and p["duplicate_keys"] == [], p
    assert p["max_depth"] == 3 and p["max_key_length"] == len("secret_note"), p
    assert p["max_string_length"] == len("do-not-leak-value"), p
    # Top-level scalars and arrays.
    p = m.profile_json_text("123")
    assert p["value_type"] == "number" and p["node_count"] == 1 and p["total_entries"] == 0 and p["max_depth"] == 1 and p["keys"] == [], p
    p = m.profile_json_text('[1, [2, 3], "xy"]')
    assert p["value_type"] == "array" and p["node_count"] == 6 and p["array_count"] == 2 and p["number_count"] == 3 and p["max_depth"] == 3, p
    assert p["max_string_length"] == 2 and p["ok"] is True, p
    p = m.profile_json_text('"hello"')
    assert p["value_type"] == "string" and p["max_string_length"] == 5 and p["ok"] is True, p
    # Empty containers are clean documents.
    for text, typ in (("{}", "object"), ("[]", "array")):
        p = m.profile_json_text(text)
        assert p["ok"] is True and p["value_type"] == typ and p["node_count"] == 1, p
    # Duplicate keys detected during parsing; last value wins for counts.
    p = m.profile_json_text('{"a": 1, "a": 2, "b": {"b": 3}}')
    assert p["duplicate_keys"] == ["a"] and p["findings"] == ["duplicate key: a"], p
    assert p["ok"] is False and p["key_count"] == 2, p
    # A repeated duplicate still lists the key once.
    p = m.profile_json_text('{"a": 1, "a": 2, "a": 3}')
    assert p["duplicate_keys"] == ["a"] and p["findings"] == ["duplicate key: a"], p
    # Empty and invalid input: kind and one finding, no traceback.
    for text in ("", "  \n\t \n"):
        p = m.profile_json_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
    for text in ('{"a": }', "[1,", "not json", "{'a': 1}"):
        p = m.profile_json_text(text)
        assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
        assert p["findings"][0].startswith("invalid json: "), p
        assert p["node_count"] == 0 and p["keys"] == [], p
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
        assert out["total_entries"] == 10 and out["node_count"] == 11, out
        dumped = json.dumps(out)
        assert "do-not-leak-value" not in dumped and "example.invalid" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
