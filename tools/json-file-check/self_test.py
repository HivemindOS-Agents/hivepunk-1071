#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import json_file_check as j

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = j.main(args)
    return rc, buf.getvalue()


def pairs(result):
    return [(f["line"], f["status"]) for f in result["findings"]]


def write(td, name, text):
    p = td / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return str(p)


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clean_obj = write(td, "clean_obj.json", '{\n  "name": "demo",\n  "items": [1, 2, 3],\n  "nested": {"a": true, "b": null}\n}\n')
        clean_arr = write(td, "clean_arr.json", '[1, "two", {"three": 3}]\n')
        clean_ws = write(td, "clean_ws.json", '  \n {"a": 1} \n\n')
        for name, path in (("object", clean_obj), ("array", clean_arr), ("padded object", clean_ws)):
            r = j.check_json(path)
            check(r["ok"] and r["findings"] == [], "clean %s file is ok" % name)
        rc, out = cli([clean_obj, clean_arr, "--json"])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["finding_count"] == 0 and data["file_count"] == 2, "CLI --json exits 0 on clean files")
        rc, out = cli([clean_obj])
        check(rc == 0 and ": ok," in out and "checked 1 file(s), 0 finding(s)" in out, "CLI exits 0 on a clean file")
        parse_err = write(td, "parse_err.json", '{\n  "a": 1,\n  "b": }\n')
        r = j.check_json(parse_err)
        check(pairs(r) == [(3, "parse_error")] and not r["ok"], "parse error reports file:line 3")
        missing_comma = write(td, "missing_comma.json", '{"a": 1 "b": 2}')
        check(pairs(j.check_json(missing_comma)) == [(1, "parse_error")], "missing comma is a parse_error on line 1")
        dup = write(td, "dup.json", '{\n  "a": 1,\n  "b": 2,\n  "a": 3\n}\n')
        r = j.check_json(dup)
        check(pairs(r) == [(3, "duplicate_key")], "duplicate key reports the later line 3")
        dup_nested = write(td, "dup_nested.json", '{"outer": {"x": 1, "x": 2}}')
        check(pairs(j.check_json(dup_nested)) == [(1, "duplicate_key")], "nested duplicate key on line 1 is flagged")
        same_key_diff_obj = write(td, "same_key_diff_obj.json", '[{"k": 1}, {"k": 2}]')
        check(j.check_json(same_key_diff_obj)["ok"], "same key in different objects is not a duplicate")
        empty = write(td, "empty.json", "")
        check(pairs(j.check_json(empty)) == [(1, "empty_file")], "zero-byte file is empty_file at line 1")
        ws_only = write(td, "ws_only.json", "  \n \t\n")
        check(pairs(j.check_json(ws_only)) == [(1, "empty_file")], "whitespace-only file is empty_file at line 1")
        trailing = write(td, "trailing.json", '{"a": 1}\n\n  garbage')
        check(pairs(j.check_json(trailing)) == [(3, "trailing_data")], "trailing non-whitespace reports line 3")
        two_values = write(td, "two_values.json", '{} {}')
        check(pairs(j.check_json(two_values)) == [(1, "trailing_data")], "second top-level value is trailing_data")
        for name, text in (("string", '"hello"'), ("number", "42"), ("boolean", "true"), ("null", "null")):
            scalar = write(td, "scalar_%s.json" % name, text)
            check(pairs(j.check_json(scalar)) == [(1, "non_container_top_level")], "top-level %s is non_container_top_level" % name)
        dup_and_trailing = write(td, "dup_and_trailing.json", '{"a": 1, "a": 2} extra')
        check(pairs(j.check_json(dup_and_trailing)) == [(1, "duplicate_key"), (1, "trailing_data")], "duplicate_key and trailing_data can co-occur")
        missing_file = str(td / "absent.json")
        check(pairs(j.check_json(missing_file)) == [(1, "unreadable")], "missing file is an unreadable finding")
        rc, out = cli([parse_err])
        check(rc == 1 and "%s:3: parse_error:" % parse_err in out, "CLI exits 1 and prints file:line parse error")
        rc, out = cli([dup, "--json"])
        data = json.loads(out)
        check(rc == 1 and data["finding_count"] == 1 and data["files"][0]["findings"][0]["status"] == "duplicate_key", "CLI --json exits 1 with duplicate_key finding")
        rc, out = cli([missing_file, clean_obj])
        check(rc == 1 and "unreadable" in out and "clean_obj.json: ok" in out, "CLI continues past an unreadable file and exits 1")
        agg = j.check_files([clean_obj, dup, trailing])
        check(agg["file_count"] == 3 and agg["finding_count"] == 2 and agg["ok"] is False, "check_files aggregates counts across files")
        check("checked 3 file(s), 2 finding(s)" in j.format_result(agg), "format_result prints the aggregate summary")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 with no arguments")
        rc, out = cli(["--json"])
        check(rc == 2, "CLI exits 2 with --json and no files")
        rc, out = cli([clean_obj, "--json", "--json"])
        check(rc == 2, "CLI exits 2 on duplicated --json")
        rc, out = cli([clean_obj, "--bogus"])
        check(rc == 2, "CLI exits 2 on an unknown flag")
        rc, out = cli([clean_obj, "-x"])
        check(rc == 2, "CLI exits 2 on a short unknown flag")
        try:
            j.check_json("")
            check(False, "check_json('') raises ValueError")
        except ValueError:
            check(True, "check_json('') raises ValueError")
        try:
            j.check_files([])
            check(False, "check_files([]) raises ValueError")
        except ValueError:
            check(True, "check_files([]) raises ValueError")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
