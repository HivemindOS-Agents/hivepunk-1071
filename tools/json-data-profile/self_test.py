"""Self-test for json_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import json_data_profile as m

CLEAN_OBJ = '{"b": [1, "SecretValue123"], "a": {"n": null, "t": true}}'
CLEAN_ARR = '[1, 2, 3]'


def main():
    p = m.profile_json_text(CLEAN_OBJ)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 2, p
    assert p["keys"] == ["a", "b", "n", "t"], p
    assert p["type_counts"] == {"array": 1, "boolean": 1, "null": 1, "number": 1, "object": 2, "string": 1}, p
    assert p["node_count"] == 7 and p["max_depth"] == 3, p
    assert "SecretValue123" not in json.dumps(p), p
    p = m.profile_json_text(CLEAN_ARR)
    assert p["ok"] is True and p["total_entries"] == 3 and p["codes"] == [], p
    assert p["node_count"] == 4 and p["max_depth"] == 2, p
    p = m.profile_json_text('"hello"')
    assert p["ok"] is True and p["total_entries"] == 1, p
    assert "hello" not in json.dumps(p), p
    p = m.profile_json_text("[]")
    assert p["ok"] is True and p["total_entries"] == 0 and p["codes"] == [], p
    for text in ("", "  \n\n"):
        p = m.profile_json_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    for text in ("{not json", "[1,]", "NaN", "Infinity", "{\"a\": 1} trailing"):
        p = m.profile_json_text(text)
        assert p["ok"] is False and p["findings"] == ["invalid JSON"], p
        assert p["codes"] == p["findings"], p
    p = m.profile_json_text('{"a": 1, "a": 2}')
    assert p["ok"] is False and any("duplicate key" in f for f in p["findings"]), p
    deep = "[" * 105 + "]" * 105
    p = m.profile_json_text(deep)
    assert p["ok"] is False and "nesting too deep" in p["findings"], p
    p = m.profile_json_text(CLEAN_OBJ.encode("utf-8"))
    assert p["ok"] is True and p["total_entries"] == 2, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.json"
        good.write_text(CLEAN_OBJ, encoding="utf-8")
        bad = root / "bad.json"
        bad.write_text("{oops", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 2 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.json"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.json")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 2 and out["codes"] == [], out
        assert "SecretValue123" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
