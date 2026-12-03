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
import line_length_check as c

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


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        def write(name, data, binary=False):
            p = td / name
            if binary:
                p.write_bytes(data)
            else:
                p.write_text(data, encoding="utf-8")
            return p
        # Clean, including exact-limit lines (100) and a short line.
        clean = write("GOOD.md", "x" * 100 + "\nshort\n" + "y" * 100 + "\n")
        r = c.check_file(str(clean))
        check(r["error"] is None and r["issue_count"] == 0 and r["lines_checked"] == 3, "clean: exact-limit lines pass, 3 lines")
        check(c.check_text("a" * 100)["issue_count"] == 0, "exact 100 is clean")
        # Over-limit: line 2 has 101, line 3 has 120.
        bad = write("BAD.md", "ok\n" + "a" * 101 + "\n" + "b" * 120 + "\n")
        r = c.check_file(str(bad))
        check(r["issue_count"] == 2, "over-limit: two findings")
        check(r["issues"][0]["line"] == 2 and r["issues"][0]["length"] == 101 and r["issues"][0]["type"] == "line_too_long", "over-limit line 2 length 101")
        check(r["issues"][1]["line"] == 3 and r["issues"][1]["length"] == 120, "over-limit line 3 length 120")
        out = c.format_result(r)
        check((str(bad) + ":2:101: line_too_long:") in out, "format: file:line:length findings")
        # Custom max: 10-char line clean at 10, too long at 9.
        check(c.check_text("0123456789", max_length=10)["issue_count"] == 0, "custom max: exact limit clean")
        r = c.check_text("0123456789", max_length=9)
        check(r["issue_count"] == 1 and r["issues"][0]["length"] == 10, "custom max: 10 > 9 reported")
        check(c.check_text("0123456789", max_length=200)["issue_count"] == 0, "custom max: larger limit clean")
        # One over-limit file under default, clean under larger max.
        r = c.check_file(str(bad), max_length=120)
        check(r["issue_count"] == 0, "custom max via check_file: clean at 120")
        # Empty file and newline-only are clean.
        empty = write("EMPTY.md", "")
        r = c.check_file(str(empty))
        check(r["error"] is None and r["issue_count"] == 0 and r["lines_checked"] == 0, "empty file is clean")
        check(c.check_text("")["issue_count"] == 0, "empty text is clean")
        check(c.check_text("\n")["issue_count"] == 0, "newline-only is clean")
        # CRLF: CR excluded from length; tab counts as one character.
        check(c.check_text("a" * 100 + "\r\n")["issue_count"] == 0, "CRLF: CR not counted")
        check(c.check_text("a" * 101 + "\r\n")["issue_count"] == 1, "CRLF: 101 chars reported")
        check(c.check_text("\t" * 100)["issue_count"] == 0, "tab counts as one character")
        # No final newline still checked.
        r = c.check_text("a" * 101)
        check(r["issue_count"] == 1 and r["lines_checked"] == 1, "missing final newline still checked")
        # Bad inputs raise ValueError.
        for bad_max, label in [(0, "zero max"), (-5, "negative max"), ("10", "string max"), (None, "None max")]:
            try:
                c.check_text("x", max_length=bad_max)
                check(False, "%s raises ValueError" % label)
            except ValueError:
                check(True, "%s raises ValueError" % label)
        try:
            c.check_text(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # Unreadable / invalid UTF-8 / directory exit 1, never clean.
        r = c.check_file(str(td / "missing.md"))
        check(r["error"] is not None and r["issue_count"] == 0, "missing file: error, not clean")
        binf = write("BIN.md", b"\xff\xfe binary\n", binary=True)
        r = c.check_file(str(binf))
        check(r["error"] is not None, "invalid UTF-8: error, not clean")
        r = c.check_file(str(td))
        check(r["error"] is not None, "directory path: error, not clean")
        # Aggregation over multiple files.
        agg = c.check_files([str(clean), str(bad)])
        check(agg["files_checked"] == 2 and agg["issue_count"] == 2 and agg["max_length"] == 100, "check_files: aggregates two files")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and ": clean" in out, "CLI clean exits 0")
        rc, out = cli([str(bad)])
        check(rc == 1 and ":2:101:" in out, "CLI over-limit exits 1 with file:line:length")
        rc, out = cli(["--max", "5", str(clean)])
        check(rc == 1 and "max" in out.lower(), "CLI --max 5 flags long lines")
        rc, out = cli(["--max=200", str(bad)])
        check(rc == 0, "CLI --max=200 exits 0")
        rc, out = cli(["--json", str(clean), str(bad)])
        data = json.loads(out)
        check(rc == 1 and data["files_checked"] == 2 and data["issue_count"] == 2 and data["files"][1]["issues"][0]["length"] == 101, "CLI --json parses, aggregates")
        rc, out = cli([str(td / "missing.md")])
        check(rc == 1 and "error:" in out, "CLI unreadable exits 1")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli([str(clean), "--max"])
        check(rc == 2, "CLI exits 2 on --max without value")
        rc, out = cli(["--max", "abc", str(clean)])
        check(rc == 2, "CLI exits 2 on non-integer --max")
        rc, out = cli(["--max", "0", str(clean)])
        check(rc == 2, "CLI exits 2 on zero --max")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
