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
import table_check as c

CHECKS = 0
PASSED = 0
FENCE = chr(96) * 3
BACKTICK = chr(96)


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


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # Clean: 3-column table, alignment variants, no edge pipes on body.
        clean = td / "GOOD.md"
        clean.write_text(
            "# T\n\n| A | B | C |\n| :--- | :---: | ---: |\n| 1 | 2 | 3 |\n1 | 2 | 3\n", encoding="utf-8")
        r = c.check_file(str(clean))
        check(r["error"] is None and r["issue_count"] == 0 and r["tables_checked"] == 1, "clean: 1 table, no issues")
        check(c.count_cells("| A | B | C |") == 3, "count_cells: edge pipes")
        check(c.count_cells("A | B") == 2, "count_cells: no edge pipes")
        check(c.count_cells("A") == 1, "count_cells: single cell")
        # Body mismatch: line 5 has 3 cells, expected 2.
        bad = td / "BAD.md"
        bad.write_text("| A | B |\n| --- | --- |\n| 1 | 2 |\n| 3 | 4 | 5 |\n", encoding="utf-8")
        r = c.check_file(str(bad))
        check(r["issue_count"] == 1 and r["issues"][0]["table"] == 1 and r["issues"][0]["line"] == 4 and r["issues"][0]["expected"] == 2 and r["issues"][0]["actual"] == 3, "body mismatch at table 1 line 4")
        # Delimiter mismatch: delimiter has 3 cells, header 2.
        delim = td / "DELIM.md"
        delim.write_text("A | B\n--- | --- | ---\n1 | 2\n", encoding="utf-8")
        r = c.check_file(str(delim))
        check(r["issue_count"] == 1 and r["issues"][0]["kind"] == "delimiter" and r["issues"][0]["line"] == 2, "delimiter mismatch at line 2")
        # Escaped pipe and code-span pipe are not separators.
        esc = td / "ESC.md"
        esc.write_text("| A | B |\n| --- | --- |\n| x " + chr(92) + "| y | " + BACKTICK + "p|q" + BACKTICK + " |\n", encoding="utf-8")
        r = c.check_file(str(esc))
        check(r["issue_count"] == 0, "escaped and code-span pipes ignored")
        check(c.count_cells("a " + chr(92) + "| b | c") == 2, "count_cells: escaped pipe")
        # Two tables: numbering increments, second table mismatch names table 2.
        two = td / "TWO.md"
        two.write_text("| A |\n| --- |\n| 1 |\n\ntext\n\n| X | Y |\n| --- | --- |\n| 1 | 2 | 3 |\n", encoding="utf-8")
        r = c.check_file(str(two))
        check(r["tables_checked"] == 2 and r["issue_count"] == 1 and r["issues"][0]["table"] == 2 and r["issues"][0]["line"] == 9, "two tables: mismatch in table 2 line 9")
        # No tables: clean. Non-table pipe lines are not a table.
        r = c.check_text("# T\n\njust | a pipe\nnot a delimiter\n")
        check(r["tables_checked"] == 0 and r["issue_count"] == 0, "no tables: clean")
        # Fenced fake table ignored; real table after fence found.
        fenced = td / "FENCED.md"
        fenced.write_text(FENCE + "\n| A | B |\n| --- |\n" + FENCE + "\n\n| A |\n| --- |\n| 1 |\n", encoding="utf-8")
        r = c.check_file(str(fenced))
        check(r["tables_checked"] == 1 and r["issue_count"] == 0, "fenced fake table ignored")
        check(c.is_delimiter_row("| :--- | ---: |"), "delimiter row recognised")
        check(not c.is_delimiter_row("| a | b |"), "non-delimiter row rejected")
        try:
            c.parse_tables(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # Format shows table and line numbers.
        out = c.format_result(c.check_file(str(bad)))
        check("table 1 line 4: column_count_mismatch:" in out, "format: table/line in output")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and "issues: 0" in out, "CLI clean exits 0")
        rc, out = cli([str(bad)])
        check(rc == 1 and "table 1 line 4:" in out, "CLI mismatch exits 1 with table/line")
        rc, out = cli(["--json", str(two)])
        check(rc == 1 and json.loads(out)["tables_checked"] == 2, "CLI --json parses, 2 tables")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "missing.md")])
        check(rc == 1 and "error:" in out, "CLI unreadable file exits 1, not clean")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
