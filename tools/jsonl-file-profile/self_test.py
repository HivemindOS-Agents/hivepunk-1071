"""Self-test for jsonl_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import jsonl_profile as m

CLEAN = '{"name": "Ada", "count": 2}\n{"name": "Bob", "ok": true}\n[1, 2]\n"hi"\n42\nnull\n'


def main():
    p = m.profile_jsonl_text(CLEAN)
    assert p["ok"] is True and p["findings"] == [], p
    assert p["total_entries"] == 6 and p["line_count"] == 6, p
    assert p["blank_line_count"] == 0 and p["invalid_line_count"] == 0, p
    assert p["keys"] == ["name", "count", "ok"] and p["key_count"] == 3, p
    assert p["type_counts"] == {"object": 2, "array": 1, "string": 1, "number": 1, "boolean": 0, "null": 1}, p
    # Blank lines are skipped and counted; CRLF and BOM handled.
    p = m.profile_jsonl_text("\ufeff{\"a\": 1}\r\n\r\n  \n{\"b\": 2}\r\n")
    assert p["ok"] is True and p["total_entries"] == 2 and p["blank_line_count"] == 2, p
    assert p["keys"] == ["a", "b"], p
    # Booleans are boolean, not number; array/scalar roots contribute no keys.
    p = m.profile_jsonl_text("true\nfalse\n[true]\n")
    assert p["type_counts"]["boolean"] == 2 and p["type_counts"]["number"] == 0 and p["type_counts"]["array"] == 1, p
    assert p["keys"] == [] and p["key_count"] == 0 and p["ok"] is True, p
    # Empty and blank-only files.
    for text in ("", "  \n\n\t "):
        p = m.profile_jsonl_text(text)
        assert p["findings"] == ["empty file"] and p["ok"] is False and p["total_entries"] == 0, p
    assert m.profile_jsonl_text("")["blank_line_count"] == 0
    assert m.profile_jsonl_text("\n\n")["blank_line_count"] == 3
    # Invalid lines: findings in line order; valid neighbours still counted.
    p = m.profile_jsonl_text('{"a": 1}\n{"a": }\nnot json\n{"b": 2}\n')
    assert p["total_entries"] == 2 and p["invalid_line_count"] == 2 and p["line_count"] == 4, p
    assert p["keys"] == ["a", "b"] and p["ok"] is False, p
    assert len(p["findings"]) == 2, p
    assert p["findings"][0].startswith("line 2: invalid json: ") and "column" in p["findings"][0], p
    assert p["findings"][1].startswith("line 3: invalid json: "), p
    # All-invalid file is not reported as empty file.
    p = m.profile_jsonl_text("nope\n")
    assert p["total_entries"] == 0 and p["invalid_line_count"] == 1 and p["findings"] != ["empty file"], p
    # Duplicate keys within a line only; same key on different lines is fine.
    p = m.profile_jsonl_text('{"a": 1, "a": 2}\n{"a": 3}\n')
    assert p["findings"] == ["line 1: duplicate key: a"] and p["ok"] is False, p
    assert p["total_entries"] == 2 and p["duplicate_key_line_count"] == 1 and p["keys"] == ["a"], p
    p = m.profile_jsonl_text('{"x": {"y": 1, "y": 2}}\n')
    assert p["findings"] == ["line 1: duplicate key: y"], p
    # Pretty-printed multi-line JSON is invalid JSONL (one value per line is required).
    p = m.profile_jsonl_text('{\n"a": 1\n}\n')
    assert p["invalid_line_count"] == 3 and p["total_entries"] == 0, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.jsonl"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.jsonl"
        bad.write_text('{"a": 1}\nbroken\n', encoding="utf-8")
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
        assert out["total_entries"] == 6 and out["keys"] == ["name", "count", "ok"], out
        # String values must not leak into the profile.
        dumped = json.dumps(out)
        assert "Ada" not in dumped and "Bob" not in dumped and '"hi"' not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
