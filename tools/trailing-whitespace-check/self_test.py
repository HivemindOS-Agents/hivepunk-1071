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
import trailing_check as c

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


def write(path, data, binary=False):
    if binary:
        path.write_bytes(data)
    else:
        path.write_text(data, encoding="utf-8")
    return path


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # Clean: ends with newline, no trailing spaces/tabs.
        clean = write(td / "GOOD.md", "# T\n\ntext\n\ttabbed\n")
        r = c.check_file(str(clean))
        check(r["error"] is None and r["issue_count"] == 0 and r["lines_checked"] == 4, "clean: no issues, 4 lines")
        # Trailing space on line 2, trailing tab on line 3.
        bad = write(td / "BAD.md", "ok\nspace \n\ttab\t\n")
        r = c.check_file(str(bad))
        check(r["issue_count"] == 2, "trailing: two findings")
        check(r["issues"][0]["line"] == 2 and r["issues"][0]["column"] == 6 and r["issues"][0]["type"] == "trailing_whitespace", "trailing space at line 2 column 6")
        check(r["issues"][1]["line"] == 3 and r["issues"][1]["column"] == 5, "trailing tab at line 3 column 5")
        out = c.format_result(r)
        check((str(bad) + ":2: trailing_whitespace:") in out, "format: file:line findings")
        # Missing final newline only.
        nonl = write(td / "NONL.md", "one\ntwo")
        r = c.check_file(str(nonl))
        check(r["issue_count"] == 1 and r["issues"][0]["type"] == "missing_final_newline" and r["issues"][0]["line"] == 2, "missing final newline at last line")
        # Trailing whitespace AND missing final newline.
        both = write(td / "BOTH.md", "one \ntwo ")
        r = c.check_file(str(both))
        check(r["issue_count"] == 3, "both kinds: 3 findings (2 trailing + 1 newline)")
        check([i["type"] for i in r["issues"]] == ["trailing_whitespace", "missing_final_newline", "trailing_whitespace"], "both kinds: sorted by line")
        # Empty file and newline-only file are clean.
        check(c.check_text("")["issue_count"] == 0, "empty text is clean")
        check(c.check_text("\n")["issue_count"] == 0, "newline-only is clean")
        check(c.check_text("   \n")["issue_count"] == 1, "whitespace-only line reported")
        # CRLF: CR is not trailing whitespace; space before CR is.
        check(c.check_text("a\r\nb\r\n")["issue_count"] == 0, "CRLF clean")
        r = c.check_text("a \r\n")
        check(r["issue_count"] == 1 and r["issues"][0]["line"] == 1, "CRLF space before CR reported")
        # Leading whitespace is fine; form feed is not trailing whitespace.
        check(c.check_text("  indented\n")["issue_count"] == 0, "leading whitespace clean")
        check(c.check_text("a\x0c\n")["issue_count"] == 0, "form feed not trailing whitespace")
        try:
            c.check_text(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # Unreadable and invalid UTF-8 exit 1, never clean.
        r = c.check_file(str(td / "missing.md"))
        check(r["error"] is not None and r["issue_count"] == 0, "missing file: error, not clean")
        binf = write(td / "BIN.md", b"\xff\xfe binary\n", binary=True)
        r = c.check_file(str(binf))
        check(r["error"] is not None, "invalid UTF-8: error, not clean")
        r = c.check_file(str(td))
        check(r["error"] is not None, "directory path: error, not clean")
        # Multiple files aggregate.
        agg = c.check_files([str(clean), str(bad)])
        check(agg["files_checked"] == 2 and agg["issue_count"] == 2, "check_files: aggregates two files")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and ": clean" in out, "CLI clean exits 0")
        rc, out = cli([str(bad)])
        check(rc == 1 and ":2: trailing_whitespace:" in out, "CLI findings exit 1 with file:line")
        rc, out = cli(["--json", str(clean), str(bad)])
        data = json.loads(out)
        check(rc == 1 and data["files_checked"] == 2 and data["issue_count"] == 2 and data["files"][1]["issues"][0]["line"] == 2, "CLI --json parses, aggregates")
        rc, out = cli([str(td / "missing.md")])
        check(rc == 1 and "error:" in out, "CLI unreadable exits 1")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
