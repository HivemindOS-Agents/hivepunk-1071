"""Self-test for json_shape_diff on in-memory and temp fixtures."""
import json
import tempfile
from pathlib import Path

import json_shape_diff as m


def main():
    # Equal documents.
    r = m.diff_json_text('{"a": 1, "b": [1, 2]}', '{"b": [1, 2], "a": 1}')
    assert r["equal"] is True and r["ok"] is True and r["counts"] == {
        "added": 0, "removed": 0, "type_changes": 0, "value_changes": 0}, r
    # Nested added/removed, sorted, dotted paths.
    r = m.diff_json_text('{"a": {"x": 1, "y": 2}}', '{"a": {"x": 1, "z": 3}}')
    assert r["added"] == ["a.z"] and r["removed"] == ["a.y"], r
    r = m.diff_values({"b": 1}, {"a": 1, "c": 2})
    assert r["added"] == ["a", "c"] and r["removed"] == ["b"], r
    # Scalar value change at a nested path; unchanged siblings untouched.
    r = m.diff_json_text('{"port": 80, "host": "x"}', '{"port": 8080, "host": "x"}')
    assert r["value_changes"] == [{"path": "port", "from": 80, "to": 8080}], r
    assert r["equal"] is False, r
    # Boolean is not number: 1 -> true is a type change, not equality.
    r = m.diff_json_text('{"flag": 1}', '{"flag": true}')
    assert r["type_changes"] == [{"path": "flag", "from": "number", "to": "boolean"}], r
    assert r["value_changes"] == [], r
    # Object -> array type change does not recurse.
    r = m.diff_json_text('{"a": {"x": 1}}', '{"a": [1]}')
    assert r["type_changes"] == [{"path": "a", "from": "object", "to": "array"}], r
    assert r["added"] == [] and r["removed"] == [], r
    # Root type change reports path $".
    r = m.diff_json_text('[1]', '"s"')
    assert r["type_changes"] == [{"path": "$", "from": "array", "to": "string"}], r
    # Arrays: element change, growth, shrinkage.
    r = m.diff_json_text('{"a": [1, 2]}', '{"a": [1, 3, 4]}')
    assert r["value_changes"] == [{"path": "a[1]", "from": 2, "to": 3}], r
    assert r["added"] == ["a[2]"] and r["removed"] == [], r
    r = m.diff_json_text('[1, 2, 3]', '[1]')
    assert r["removed"] == ["$[1]", "$[2]"], r
    # Null vs missing key are different.
    r = m.diff_json_text('{"a": null}', '{}')
    assert r["removed"] == ["a"] and r["value_changes"] == [], r
    r = m.diff_json_text('{"a": null}', '{"a": 0}')
    assert r["type_changes"] == [{"path": "a", "from": "null", "to": "number"}], r
    # Numbers: 1 and 1.0 are equal values of the same type.
    r = m.diff_json_text('{"a": 1}', '{"a": 1.0}')
    assert r["equal"] is True, r
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        fa = root / "a.json"; fa.write_text('{"x": 1}', encoding="utf-8")
        fb = root / "b.json"; fb.write_text('{"x": 2, "y": true}', encoding="utf-8")
        bad = root / "bad.json"; bad.write_text('{oops', encoding="utf-8")
        disp_a, disp_b, res, errs = m.diff_paths(str(fa), str(fb))
        assert (disp_a, disp_b, errs) == (str(fa), str(fb), []), errs
        assert res["added"] == ["y"] and res["value_changes"][0]["path"] == "x", res
        assert m.diff_paths(str(fa), str(root / "nope.json"))[3][0].endswith("file not found")
        assert "invalid JSON" in m.diff_paths(str(bad), str(fa))[3][0]
        assert m.main([str(fa), str(fa)]) == 0
        assert m.main([str(fa), str(fb)]) == 1
        assert m.main(["--format=json", str(fa), str(fb)]) == 1
        assert m.main(["--format=json", str(fa), str(fa)]) == 0
        assert m.main([str(fa), str(root / "nope.json")]) == 1
        assert m.main([str(bad), str(fa)]) == 1
        assert m.main([str(fa)]) == 2
        assert m.main([str(fa), str(fb), str(fa)]) == 2
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(fa), str(fb)]) == 2
        assert m.main(["--bogus", str(fa), str(fb)]) == 2
        out = json.loads(json.dumps(m.diff_paths(str(fa), str(fb))[2]))
        assert out["counts"]["added"] == 1 and out["equal"] is False, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
