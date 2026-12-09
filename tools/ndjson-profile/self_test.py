"""Self-test for ndjson_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import ndjson_profile as m

CLEAN = '{"name": "Ada", "port": 8080}\n{"name": "Bob", "debug": true}\n[1, 2]\n"hi"\n\n42\n'


def main():
    p = m.profile_ndjson_text(CLEAN)
    assert p["total_lines"] == 6 and p["blank_lines"] == 1 and p["valid_lines"] == 5, p
    assert p["invalid_lines"] == [] and p["findings"] == [] and p["ok"] is True, p
    assert p["entry_count"] == 5 and p["object_count"] == 2, p
    assert p["array_count"] == 1 and p["scalar_count"] == 2, p
    assert p["keys"] == ["debug", "name", "port"], p
    assert p["key_counts"] == {"debug": 1, "name": 2, "port": 1}, p
    # Empty file.
    p = m.profile_ndjson_text("")
    assert p["findings"] == ["empty file"] and p["ok"] is False and p["valid_lines"] == 0, p
    # Mixed: invalid lines keep exact numbers; valid kinds still counted.
    p = m.profile_ndjson_text('{"a": 1}\nnot json\ntrue\n{"a": 2, "b": null}\n{"oops": }\n')
    assert p["total_lines"] == 5 and p["valid_lines"] == 3, p
    assert p["invalid_lines"] == [2, 5], p
    assert p["findings"] == ["line 2: invalid JSON", "line 5: invalid JSON"], p
    assert p["object_count"] == 2 and p["array_count"] == 0 and p["scalar_count"] == 1, p
    assert p["keys"] == ["a", "b"] and p["key_counts"] == {"a": 2, "b": 1}, p
    assert p["ok"] is False, p
    # BOM and CRLF.
    p = m.profile_ndjson_text("\ufeff{\"x\": 1}\r\n[true]\r\n")
    assert p["valid_lines"] == 2 and p["keys"] == ["x"] and p["ok"] is True, p
    # Null / numbers / strings are scalars; nested keys are not top-level.
    p = m.profile_ndjson_text('null\n-1.5\n"s"\n{"outer": {"inner": 1}}\n')
    assert p["scalar_count"] == 3 and p["object_count"] == 1 and p["keys"] == ["outer"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.ndjson"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.ndjson"
        bad.write_text('{"a": 1}\nnope\n', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.ndjson"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.ndjson")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["valid_lines"] == 5 and out["key_counts"]["name"] == 2, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
