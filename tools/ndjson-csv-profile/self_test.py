"""Self-test for ndjson_csv_profile on temp fixtures. Standalone."""
import contextlib
import io
import json
import tempfile
from pathlib import Path

import ndjson_csv_profile as m

CLEAN = (
    '{"name":"a","count":1,"tags":["x"]}\n'
    '{"name":"b","count":2.5,"extra":null,"active":true}\n'
)
DIRTY = (
    '{"a":1,"a":2,"b":{"x":1,"x":2}}\n'
    '\n'
    'not json\n'
    '[1,2]\n'
    '"hi"\n'
)


def run_cli(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = m.main(args)
    return code, buf.getvalue()


def main():
    p = m.profile_ndjson_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["line_count"] == 2 and p["record_count"] == 2, p
    assert p["blank_lines"] == [] and p["invalid_lines"] == [], p
    assert p["duplicate_keys"] == [] and p["findings"] == [], p
    assert p["record_types"] == {"object": 2}, p
    assert p["max_depth"] == 2, p
    assert p["fields"]["name"] == {"count": 2, "types": {"string": 2}}, p
    assert p["fields"]["count"] == {"count": 2, "types": {"number": 2}}, p
    assert p["fields"]["tags"] == {"count": 1, "types": {"array": 1}}, p
    assert p["fields"]["extra"] == {"count": 1, "types": {"null": 1}}, p
    assert p["fields"]["active"] == {"count": 1, "types": {"boolean": 1}}, p
    assert "a" not in json.dumps(p) or p["fields"].get("a") is None, p
    # Values are never echoed in the profile.
    assert '"a"' not in json.dumps(p["fields"]), p

    p = m.profile_ndjson_text(DIRTY)
    assert p["ok"] is False, p
    assert p["line_count"] == 5 and p["record_count"] == 3, p
    assert p["blank_lines"] == [2], p
    assert p["invalid_lines"] == [3], p
    assert p["duplicate_keys"] == [{"line": 1, "keys": ["a"]}], p
    assert p["record_types"] == {"array": 1, "object": 1, "string": 1}, p
    assert p["max_depth"] == 2, p
    assert p["fields"]["a"] == {"count": 1, "types": {"number": 1}}, p
    assert p["fields"]["b"] == {"count": 1, "types": {"object": 1}}, p
    assert p["findings"] == p["codes"], p
    assert "blank line: 2" in p["findings"], p
    assert "invalid line: 3" in p["findings"], p
    assert any("duplicate top-level keys line 1" in f for f in p["findings"]), p

    # Nested-only duplicate is not a top-level duplicate.
    p = m.profile_ndjson_text('{"outer":{"x":1,"x":2}}\n')
    assert p["ok"] is True and p["duplicate_keys"] == [], p
    assert p["max_depth"] == 2, p

    # Scalar-only and empty-container records.
    p = m.profile_ndjson_text('42\ntrue\nnull\n[]\n{}\n')
    assert p["ok"] is True and p["record_count"] == 5, p
    assert p["record_types"] == {"array": 1, "boolean": 1, "null": 1,
                                  "number": 1, "object": 1}, p
    assert p["fields"] == {} and p["max_depth"] == 1, p

    # Empty and blank-only inputs are findings, not clean.
    p = m.profile_ndjson_text("")
    assert p["kind"] == "empty" and p["ok"] is False, p
    assert p["findings"] == ["empty file"] and p["codes"] == ["empty file"], p
    assert p["line_count"] == 0 and p["record_count"] == 0, p
    p = m.profile_ndjson_text("\n  \n")
    assert p["line_count"] == 2 and p["record_count"] == 0, p
    assert p["blank_lines"] == [1, 2] and p["ok"] is False, p

    # NaN is not valid JSON here; trailing content on a line is invalid.
    p = m.profile_ndjson_text('{"a":NaN}\n{"a":1} {"b":2}\n')
    assert p["invalid_lines"] == [1, 2] and p["record_count"] == 0, p

    # Mixed-type field across records.
    p = m.profile_ndjson_text('{"v":1}\n{"v":"s"}\n{"w":[]}\n')
    assert p["fields"]["v"] == {"count": 2,
                                  "types": {"number": 1, "string": 1}}, p
    assert p["max_depth"] == 2, p

    assert m.profile_path("no-such-file.ndjson")[2] == ["file not found"]

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        clean = root / "clean.ndjson"
        clean.write_text(CLEAN, encoding="utf-8")
        dirty = root / "dirty.jsonl"
        dirty.write_text(DIRTY, encoding="utf-8")
        code, out = run_cli([str(clean)])
        assert code == 0 and "field name:" in out, (code, out)
        code, out = run_cli([str(dirty)])
        assert code == 1 and "FINDING" in out, (code, out)
        code, out = run_cli(["--format", "json", str(clean)])
        assert code == 0, (code, out)
        data = json.loads(out)
        assert data["files"][0]["profile"]["record_count"] == 2, data
        assert data["files"][0]["errors"] == [], data
        code, out = run_cli(["--format=json", str(dirty)])
        assert code == 1, (code, out)
        data = json.loads(out)
        prof = data["files"][0]["profile"]
        assert prof["invalid_lines"] == [3], data
        assert prof["duplicate_keys"] == [{"line": 1, "keys": ["a"]}], data
        code, _ = run_cli([str(root / "nope.ndjson")])
        assert code == 1, code
        code, _ = run_cli([])
        assert code == 2, code
        code, _ = run_cli(["--format"])
        assert code == 2, code
        code, _ = run_cli(["--format", "yaml", str(clean)])
        assert code == 2, code
        code, _ = run_cli(["--bogus", str(clean)])
        assert code == 2, code
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
