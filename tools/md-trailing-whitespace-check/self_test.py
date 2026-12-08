#!/usr/bin/env python3
"""Standalone self-test for md_trailing_ws_check.

Stdlib only, no network. Creates fixtures in a
temporary directory at run time, imports only
md_trailing_ws_check from this folder. Run alone
here:

    python3 self_test.py; echo exit=$?

Exits 0 only when every check passes, otherwise 1.
Status when written: UNRUN (no pass claimed).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import md_trailing_ws_check as mtw

CHECKS = []


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


def run_cli(args):
    here = os.path.dirname(os.path.abspath(__file__))
    proc = subprocess.run(
        [sys.executable, os.path.join(here, "md_trailing_ws_check.py")] + args,
        capture_output=True, text=True)
    return proc


def lines_of(result):
    return [mtw.format_finding(i) for i in result]


with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "note.md")

    # Clean: plain lines, empty lines, punctuation endings.
    clean = "# Title\n\nSome text.\n- item\n"
    r = mtw.scan_text(clean, src)
    check("clean text has no findings", r == [], r)
    check("clean format produces no lines", lines_of(r) == [], lines_of(r))

    # Trailing space on one line, at its line number.
    r = mtw.scan_text("intro\n" + "bad line " + "\nnext\n", src)
    check("trailing space reported once", len(r) == 1, r)
    check("trailing space at line 2", r and r[0]["line"] == 2, r)
    check("format is TRAILING_WS <source>:<line>",
          lines_of(r) == ["TRAILING_WS %s:2" % src], lines_of(r))

    # Trailing tab, and a line with several trailing spaces.
    r = mtw.scan_text("tabbed\t\nspaced   \n", src)
    check("trailing tab and spaces both reported",
          lines_of(r) == ["TRAILING_WS %s:1" % src, "TRAILING_WS %s:2" % src],
          lines_of(r))

    # Whitespace-only line is flagged; empty line is not.
    r = mtw.scan_text("\n   \n\t \nend\n", src)
    check("whitespace-only lines flagged in order",
          [i["line"] for i in r] == [2, 3], r)

    # Multiple offending lines keep order and numbers.
    text = "ok\nbad \nok\nbad\t\nbad \n"
    r = mtw.scan_text(text, src)
    check("multiple lines reported in order",
          [i["line"] for i in r] == [2, 4, 5], r)

    # Two trailing spaces (hard break) are still flagged.
    r = mtw.scan_text("hard break  \nafter\n", src)
    check("two trailing spaces are flagged", len(r) == 1, r)

    # Leading whitespace only is clean; interior spaces clean.
    r = mtw.scan_text("   indented\n  - item with spaces inside\n", src)
    check("leading/interior whitespace is clean", r == [], r)

    # Final line without a newline is checked the same way.
    r = mtw.scan_text("clean", src)
    check("final clean line without newline is clean", r == [], r)
    r = mtw.scan_text("ok\nbad ", src)
    check("final trailing line without newline flagged",
          lines_of(r) == ["TRAILING_WS %s:2" % src], lines_of(r))

    # CR/LF line endings are not treated as trailing ws.
    r = mtw.scan_text("ok\r\nbad \r\n", src)
    check("CRLF endings not flagged, content checked",
          lines_of(r) == ["TRAILING_WS %s:2" % src], lines_of(r))

    # scan_paths on real temp files.
    ok_path = Path(tmp) / "ok.md"
    bad_path = Path(tmp) / "bad.md"
    ok_path.write_text(clean, encoding="utf-8")
    bad_path.write_text("ok\nbad \n", encoding="utf-8")
    findings, errors = mtw.scan_paths([str(ok_path), str(bad_path)])
    check("scan_paths finds one trailing line", len(findings) == 1, findings)
    check("scan_paths names the bad file",
          findings and bad_path.name in findings[0]["source"], findings)
    check("scan_paths has no errors", errors == [], errors)
    findings, errors = mtw.scan_paths([os.path.join(tmp, "missing.md")])
    check("scan_paths reports missing file as error",
          len(errors) == 1 and findings == [], (findings, errors))

    # CLI: clean file exits 0.
    proc = run_cli([str(ok_path)])
    check("CLI exits 0 on clean file", proc.returncode == 0, proc.returncode)
    check("CLI prints ok line on clean file", "ok:" in proc.stdout, proc.stdout)
    check("CLI no traceback on clean file", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: dirty file exits 1 with the exact line.
    proc = run_cli([str(bad_path)])
    check("CLI exits 1 on dirty file", proc.returncode == 1, proc.returncode)
    check("CLI prints TRAILING_WS line",
          proc.stdout.strip() == "TRAILING_WS %s:2" % bad_path, proc.stdout)
    check("CLI no traceback on findings", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: usage errors exit 2.
    for args in ([], ["--help"], [str(ok_path), "--x"]):
        proc = run_cli(args)
        check("CLI exits 2 on usage error %r" % (args,), proc.returncode == 2, proc.returncode)
        check("CLI prints usage on exit 2 for %r" % (args,), "usage:" in proc.stdout, proc.stdout)
        check("CLI no traceback on exit 2 for %r" % (args,), "Traceback" not in proc.stderr, proc.stderr)

    # CLI: missing file exits 1, no traceback.
    proc = run_cli([os.path.join(tmp, "missing.md")])
    check("CLI exits 1 on missing file", proc.returncode == 1, proc.returncode)
    check("CLI prints ERROR on missing file", proc.stdout.startswith("ERROR"), proc.stdout)
    check("CLI no traceback on missing file", "Traceback" not in proc.stderr, proc.stderr)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
