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
import csv_schema_check as c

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
        rc = c.main(args)
    return rc, buf.getvalue()


def statuses(result):
    return [f["status"] for f in result["findings"]]


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clean = td / "clean.csv"
        clean.write_text("name,age,city\nAnn,30,Oslo\nBo,41,Lima\n", encoding="utf-8")
        r = c.check_csv(str(clean))
        check(r["ok"] and r["findings"] == [] and r["row_count"] == 2, "clean file has no findings and 2 data rows")
        check(r["header"] == ["name", "age", "city"], "clean file header recorded")
        rc, out = cli([str(clean)])
        check(rc == 0 and "clean.csv: ok" in out and "checked 1 file(s), 0 finding(s)" in out, "CLI exits 0 on clean file with summary line")
        rc, out = cli([str(clean), "--json"])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["files"][0]["ok"] is True, "CLI --json exits 0 on clean file")
        bad = td / "bad.csv"
        bad.write_text("name,age,name,\nAnn,30,Oslo,x,extra\nBo,41\n\n,,\nCy,22,Perth,y\n", encoding="utf-8")
        r = c.check_csv(str(bad))
        got = statuses(r)
        check(got == ["duplicate_header", "empty_header", "column_count", "column_count", "blank_row", "blank_row"], "duplicate/empty header, wide+narrow rows and both blank rows flagged in order: %s" % got)
        lines = [f["line"] for f in r["findings"]]
        check(lines == [1, 1, 2, 3, 4, 5], "findings carry file line numbers 1,1,2,3,4,5: %s" % lines)
        check(not r["ok"] and r["row_count"] == 3, "bad file not ok; blank rows not counted as data rows")
        check("expected 4 column(s), found 5" in r["findings"][2]["detail"], "column_count detail shows expected and found counts")
        rc, out = cli([str(bad)])
        check(rc == 1 and ("%s:1: duplicate_header:" % bad) in out and ("%s:4: blank_row:" % bad) in out, "CLI exits 1 and prints file:line findings")
        rc, out = cli([str(bad), "--json"])
        data = json.loads(out)
        check(rc == 1 and data["finding_count"] == 6 and data["ok"] is False, "CLI --json exits 1 with finding_count 6")
        quoted = td / "quoted.csv"
        quoted.write_text('a,b\n"x,y",2\n"line1\nline2",3\n', encoding="utf-8")
        r = c.check_csv(str(quoted))
        check(r["ok"] and r["row_count"] == 2, "quoted commas and quoted newline are not column mismatches")
        empty = td / "empty.csv"
        empty.write_text("", encoding="utf-8")
        r = c.check_csv(str(empty))
        check(statuses(r) == ["missing_header"] and not r["ok"], "empty file is a missing_header finding")
        rc, out = cli([str(empty)])
        check(rc == 1, "CLI exits 1 on empty file")
        blank_first = td / "blank_first.csv"
        blank_first.write_text("\na,b\n1,2\n", encoding="utf-8")
        r = c.check_csv(str(blank_first))
        check("missing_header" in statuses(r), "blank first row is a missing_header finding")
        bom = td / "bom.csv"
        bom.write_bytes(b"\xef\xbb\xbfa,b\n1,2\n")
        r = c.check_csv(str(bom))
        check(r["ok"] and r["header"] == ["a", "b"], "UTF-8 BOM is stripped from the first header name")
        r = c.check_csv(str(td / "nope.csv"))
        check(statuses(r) == ["unreadable"] and not r["ok"], "missing file is an unreadable finding, not an exception")
        rc, out = cli([str(td / "nope.csv")])
        check(rc == 1 and "unreadable" in out, "CLI exits 1 (not 2) for an unreadable file")
        undec = td / "undec.csv"
        undec.write_bytes(b"a,b\n\xff\xfe,2\n")
        r = c.check_csv(str(undec))
        check(any(s in ("parse_error", "unreadable") for s in statuses(r)), "invalid UTF-8 is a parse/unreadable finding")
        rc, out = cli([str(clean), str(bad)])
        data_out = out
        check(rc == 1 and "checked 2 file(s)" in data_out, "CLI checks multiple files and exits 1 if any has findings")
        agg = c.check_files([str(clean), str(clean)])
        check(agg["ok"] and agg["file_count"] == 2 and agg["finding_count"] == 0, "check_files aggregates clean files")
        try:
            c.check_csv("")
            check(False, "check_csv('') raises ValueError")
        except ValueError:
            check(True, "check_csv('') raises ValueError")
        try:
            c.check_files([])
            check(False, "check_files([]) raises ValueError")
        except ValueError:
            check(True, "check_files([]) raises ValueError")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without files")
        rc, out = cli(["--json"])
        check(rc == 2, "CLI exits 2 with --json and no files")
        rc, out = cli([str(clean), "--json", "--json"])
        check(rc == 2, "CLI exits 2 on duplicated --json")
        rc, out = cli([str(clean), "--bogus"])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(clean), "-x"])
        check(rc == 2, "CLI exits 2 on short unknown flag")
        ws = td / "ws.csv"
        ws.write_text(" a , b \n 1 , 2 \n", encoding="utf-8")
        r = c.check_csv(str(ws))
        check(r["ok"], "header names with surrounding spaces are not false duplicates/empties")
        dup_ws = td / "dup_ws.csv"
        dup_ws.write_text("a,b, a \n1,2,3\n", encoding="utf-8")
        r = c.check_csv(str(dup_ws))
        check(statuses(r) == ["duplicate_header"], "header duplicate after stripping whitespace is flagged")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
