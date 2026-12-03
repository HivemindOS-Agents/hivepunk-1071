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
import text_encoding_check as t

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
        rc = t.main(args)
    return rc, buf.getvalue()


def types(result):
    return [f["type"] for f in result["findings"]]


def line_of(result, ftype):
    for f in result["findings"]:
        if f["type"] == ftype:
            return f["line"]
    return None


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        def write(name, data):
            p = root / name
            p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
            return p
        clean = write("clean.txt", "hello\nworld\n")
        r = t.check_file(str(clean))
        check(r["ok"] is True and r["error"] is None and r["finding_count"] == 0, "clean LF file ok")
        check("ok:" in t.format_result(r), "clean message")
        rc, out = cli([str(clean)])
        check(rc == 0 and "ok:" in out, "CLI clean exits 0")
        rc, out = cli(["--json", str(clean)])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["findings"] == [], "CLI --json clean parses")
        crlf = write("crlf.txt", b"a\r\nb\r\n")
        r = t.check_file(str(crlf))
        check(r["ok"] is True, "pure CRLF file is clean (not mixed)")
        empty = write("empty.txt", b"")
        check(t.check_file(str(empty))["ok"] is True, "empty file ok")
        nofinal = write("nofinal.txt", "no final newline")
        check(t.check_file(str(nofinal))["ok"] is True, "missing final newline not flagged")
        # BOM
        bom = write("bom.txt", b"\xef\xbb\xbfhello\n")
        r = t.check_file(str(bom))
        check(types(r) == ["utf8_bom"] and line_of(r, "utf8_bom") == 1, "UTF-8 BOM flagged at line 1")
        # Invalid UTF-8, line number from newlines before bad byte
        bad = write("bad.txt", b"ok\nbad \xff byte\n")
        r = t.check_file(str(bad))
        check(types(r) == ["invalid_utf8"] and line_of(r, "invalid_utf8") == 2, "invalid UTF-8 flagged at line 2")
        check(r["ok"] is False and r["error"] is None, "invalid UTF-8 is a finding, not unreadable error")
        # Mixed endings: CRLF first, LF second -> line 3
        mixed = write("mixed.txt", b"a\r\nb\r\nc\n")
        r = t.check_file(str(mixed))
        check(types(r) == ["mixed_line_endings"] and line_of(r, "mixed_line_endings") == 3, "mixed CRLF then LF flagged at line 3")
        mixed2 = write("mixed2.txt", b"a\nb\nc\r\n")
        r = t.check_file(str(mixed2))
        check(types(r) == ["mixed_line_endings"] and line_of(r, "mixed_line_endings") == 3, "mixed LF then CRLF flagged at line 3")
        # Trailing whitespace per line
        trail = write("trail.txt", "ok\nspace \n\ttab\t\n")
        r = t.check_file(str(trail))
        check(types(r) == ["trailing_whitespace", "trailing_whitespace"], "trailing space and tab flagged (2 findings)")
        check([f["line"] for f in r["findings"]] == [2, 3], "trailing whitespace lines 2 and 3")
        # Combined findings are sorted by line
        combo = write("combo.txt", b"\xef\xbb\xbftrail \r\nlone\n")
        r = t.check_file(str(combo))
        check(sorted(types(r)) == ["mixed_line_endings", "trailing_whitespace", "utf8_bom"], "combined file reports BOM, trailing, mixed")
        check([f["line"] for f in r["findings"]] == sorted(f["line"] for f in r["findings"]), "findings sorted by line")
        # Library helpers
        r = t.check_text("a \nb\n", source="mem")
        check(r["ok"] is False and r["file"] == "mem" and types(r) == ["trailing_whitespace"], "check_text flags trailing space")
        check(t.check_text("plain\n")["ok"] is True, "check_text clean")
        check(t.check_bytes(b"\xef\xbb\xbfx\n")["finding_count"] == 1, "check_bytes flags BOM")
        for fn, arg in [(t.check_text, None), (t.check_text, 123), (t.check_bytes, "text"), (t.check_bytes, None)]:
            try:
                fn(arg)
                check(False, "%s(%r) raises ValueError" % (fn.__name__, arg))
            except ValueError:
                check(True, "%s(%r) raises ValueError" % (fn.__name__, arg))
        # Read errors
        rc, out = cli([str(root / "missing.txt")])
        check(rc == 1 and "error:" in out and "unreadable" in out, "CLI missing file exits 1")
        rc, out = cli([str(root)])
        check(rc == 1 and "error:" in out, "CLI directory exits 1")
        r = t.check_file(str(root / "missing.txt"))
        check(r["ok"] is False and r["error"] is not None and types(r) == ["unreadable"], "check_file missing file unreadable shape")
        # CLI findings output and JSON
        rc, out = cli([str(trail)])
        check(rc == 1 and "trail.txt:2: trailing_whitespace:" in out, "CLI prints file:line findings")
        rc, out = cli(["--json", str(bad)])
        data = json.loads(out)
        check(rc == 1 and data["ok"] is False and data["findings"][0]["type"] == "invalid_utf8", "CLI --json invalid UTF-8 parses and exits 1")
        # Usage
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli([str(clean), str(trail)])
        check(rc == 2, "CLI exits 2 with two paths")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
