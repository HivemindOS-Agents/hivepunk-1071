"""Self-test for jsonl_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import jsonl_profile as m

CLEAN = '{"host": "example", "port": 8080}\n{"host": "other", "tls": true}\n[1, 2]\n"text"\n42\nnull\n'


def main():
    p = m.profile_jsonl_text(CLEAN)
    assert p["line_count"] == 6 and p["total_entries"] == 6, p
    assert p["object_count"] == 2 and p["array_count"] == 1 and p["scalar_count"] == 3, p
    assert p["types"] == ["object", "object", "array", "string", "number", "null"], p
    assert p["keys"] == ["host", "port", "tls"], p
    assert p["key_counts"] == {"host": 2, "port": 1, "tls": 1}, p
    assert p["findings"] == [] and p["ok"] is True, p
    # CRLF, BOM and blank lines.
    p = m.profile_jsonl_text("\ufeff{" + '"a": 1}\r\n\r\n{"b": 2}\r\n')
    assert p["ok"] is True and p["total_entries"] == 2 and p["blank_lines"] == 1, p
    assert p["keys"] == ["a", "b"], p
    # Booleans are scalars, distinct in types from numbers.
    p = m.profile_jsonl_text("true\n1\n")
    assert p["types"] == ["boolean", "number"] and p["scalar_count"] == 2, p
    # Empty and blank-only files.
    p = m.profile_jsonl_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    p = m.profile_jsonl_text("\n  \n")
    assert p["findings"] == ["empty file"] and p["blank_lines"] == 2, p
    # Invalid lines: findings in line order, valid neighbours still counted.
    # Fixture lines: 1 valid object, 2 invalid, 3 invalid (# comment), 4 valid array.
    # Fixed from line 4 to line 3: runner failure showed test expected 4 for the
    # second invalid line, which is line 3 in this fixture.
    p = m.profile_jsonl_text('{"a": 1}\nnot json\n# comment\n[2]\n')
    assert p["total_entries"] == 2 and p["invalid_lines"] == 2, p
    assert [f.split(':')[0] for f in p["findings"]] == ["line 2", "line 3"], p
    assert all(f.startswith(("line 2: invalid JSON", "line 3: invalid JSON")) for f in p["findings"]), p
    assert p["ok"] is False, p
    # Duplicate keys inside one object follow json semantics (last wins,
    # counted once for that object).
    p = m.profile_jsonl_text('{"a": 1, "a": 2}\n')
    assert p["key_counts"] == {"a": 1}, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.jsonl"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.jsonl"
        bad.write_text('{"a": 1}\noops\n', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.jsonl"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.jsonl")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 6 and out["key_counts"]["host"] == 2, out
        # Values must not leak into the profile.
        assert "example" not in json.dumps(out) and "other" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
