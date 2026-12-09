"""Self-test for mt_jsonl_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_jsonl_profile as m

CLEAN = '{"name": "Ada", "age": 36}\n{"name": "Ben", "age": 28}\n'


def main():
    p = m.profile_jsonl_text(CLEAN)
    assert p == {"total_lines": 2, "blank_lines": 0, "record_count": 2, "valid_count": 2, "invalid_lines": [], "object_count": 2, "non_object_count": 0, "keys": ["age", "name"], "missing_by_key": {"age": 0, "name": 0}, "duplicate_record_count": 0, "findings": [], "ok": True}, p
    # Empty and blank-only are findings.
    for txt, total, blank in (("", 0, 0), ("\n  \n", 2, 2)):
        p = m.profile_jsonl_text(txt)
        assert p["total_lines"] == total and p["blank_lines"] == blank, p
        assert p["record_count"] == 0 and p["findings"] == ["empty file"] and p["ok"] is False, p
    # Invalid JSON, non-object, duplicates, missing keys, blanks.
    p = m.profile_jsonl_text('{"a": 1, "b": 2}\n\nnot json\n[1, 2]\n{"a": 1}\n{"b": 2, "a": 1}\n')
    assert p["total_lines"] == 6 and p["blank_lines"] == 1, p
    assert p["record_count"] == 5 and p["valid_count"] == 4, p
    assert p["invalid_lines"] == [3] and p["object_count"] == 3 and p["non_object_count"] == 1, p
    assert p["keys"] == ["a", "b"] and p["missing_by_key"] == {"a": 0, "b": 1}, p
    assert p["duplicate_record_count"] == 1, p
    assert p["findings"] == ["line 3: invalid JSON", "line 4: non-object record", "duplicate records: 1"], p
    # Duplicate detection ignores key order and spacing.
    p = m.profile_jsonl_text('{"x": 1, "y": 2}\n{"y":2,"x":1}\n')
    assert p["duplicate_record_count"] == 1 and p["findings"] == ["duplicate records: 1"], p
    # Scalar records are non-object findings.
    p = m.profile_jsonl_text('42\n"hi"\nnull\ntrue\n')
    assert p["non_object_count"] == 4 and p["object_count"] == 0, p
    assert p["findings"] == ["line 1: non-object record", "line 2: non-object record", "line 3: non-object record", "line 4: non-object record"], p
    # BOM ignored; nested values fine; number formatting canonicalised by value.
    p = m.profile_jsonl_text("\ufeff" + '{"a": {"n": [1, 2]}}\n')
    assert p["valid_count"] == 1 and p["ok"] is True, p
    p = m.profile_jsonl_text('{"a": 1}\n{"a": 1.0}\n')
    assert p["duplicate_record_count"] == 0, p
    # CRLF endings.
    p = m.profile_jsonl_text('{"a": 1}\r\n{"a": 2}\r\n')
    assert p["total_lines"] == 2 and p["valid_count"] == 2 and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.jsonl"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.jsonl"; bad.write_text('{"a": 1}\nboolean\n42\n', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.jsonl"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.jsonl")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["keys"] == ["age", "name"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
