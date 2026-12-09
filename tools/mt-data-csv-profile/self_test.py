"""Self-test for mt_data_jsonl_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_data_jsonl_check as m

VALID = '{"name": "Ada", "age": 36}\n{"name": "Bo", "age": 41}\n'


def main():
    p = m.profile_jsonl_text(VALID)
    assert p == {"total_lines": 2, "blank_lines": 0, "record_count": 2,
                 "valid_count": 2, "invalid_lines": [], "object_count": 2,
                 "non_object_count": 0, "keys": ["age", "name"],
                 "missing_by_key": {"age": 0, "name": 0},
                 "duplicate_record_count": 0, "findings": []}, p
    # Empty / blank-only text.
    assert m.profile_jsonl_text("")["findings"] == ["empty file"]
    p = m.profile_jsonl_text("\n\n")
    assert p["total_lines"] == 2 and p["blank_lines"] == 2 and p["findings"] == ["empty file"], p
    # Blank lines between records are counted, not findings.
    p = m.profile_jsonl_text('{"a": 1}\n\n{"a": 2}\n')
    assert p["blank_lines"] == 1 and p["findings"] == [] and p["record_count"] == 2, p
    # Invalid JSON line numbers.
    p = m.profile_jsonl_text('{"a": 1}\nnot json\n{"a": 2}\n')
    assert p["invalid_lines"] == [2] and p["valid_count"] == 2, p
    assert p["findings"] == ["line 2: invalid JSON"], p
    # Non-object records are findings.
    p = m.profile_jsonl_text('{"a": 1}\n[1, 2]\n')
    assert p["non_object_count"] == 1 and p["object_count"] == 1, p
    assert p["findings"] == ["line 2: non-object record"], p
    # Missing keys per union key.
    p = m.profile_jsonl_text('{"a": 1, "b": 2}\n{"a": 3}\n{"b": 4, "c": 5}\n')
    assert p["keys"] == ["a", "b", "c"], p
    assert p["missing_by_key"] == {"a": 1, "b": 1, "c": 2}, p
    # Duplicates use canonical JSON: key order does not matter.
    p = m.profile_jsonl_text('{"a": 1, "b": 2}\n{"b": 2, "a": 1}\n{"a": 1, "b": 2}\n')
    assert p["duplicate_record_count"] == 2, p
    assert p["findings"] == ["duplicate records: 2"], p
    # BOM ignored.
    assert m.profile_jsonl_text("\ufeff{\"a\": 1}\n")["object_count"] == 1
    # Scalars are valid JSON but non-object findings.
    p = m.profile_jsonl_text('1\n"x"\ntrue\n')
    assert p["valid_count"] == 3 and p["non_object_count"] == 3 and p["keys"] == [], p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.jsonl"; good.write_text(VALID, encoding="utf-8")
        bad = root / "bad.jsonl"; bad.write_text('{"a": 1}\noops\n', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["record_count"] == 2
        assert m.profile_path(str(root / "nope.jsonl"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.jsonl")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert json.loads(json.dumps(m.profile_path(str(good))[1]))["record_count"] == 2
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
