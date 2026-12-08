#!/usr/bin/env python3
"""Standalone self-test for md_long_line_check.

Stdlib only, no network. Creates fixtures in a
temporary directory at run time, imports only
md_long_line_check from this folder. Run alone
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

import md_long_line_check as mlc

CHECKS = []


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


def run_cli(args):
    here = os.path.dirname(os.path.abspath(__file__))
    proc = subprocess.run(
        [sys.executable, os.path.join(here, "md_long_line_check.py")] + args,
        capture_output=True, text=True)
    return proc


def lines_of(result):
    return [mlc.format_finding(i) for i in result]


with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "note.md")

    # Default max is 120.
    check("default max is 120", mlc.DEFAULT_MAX == 120, mlc.DEFAULT_MAX)

    # Clean: short lines, empty lines, exactly 120 chars.
    clean = "# Title\n\n" + "x" * 120 + "\nshort\n"
    r = mlc.scan_text(clean, src)
    check("clean text has no findings", r == [], r)

    # One character over the default max is flagged with length.
    r = mlc.scan_text("ok\n" + "y" * 121 + "\n", src)
    check("121-char line reported once", len(r) == 1, r)
    check("121-char line at line 2 with length",
          r and r[0]["line"] == 2 and r[0]["length"] == 121, r)
    check("format is LONG_LINE <source>:<line>:<length>",
          lines_of(r) == ["LONG_LINE %s:2:121" % src], lines_of(r))

    # Boundary: 119 clean, 120 clean, 121 flagged.
    for n, want in ((119, 0), (120, 0), (121, 1)):
        r = mlc.scan_text("z" * n + "\n", src)
        check("length %d -> %d finding(s)" % (n, want), len(r) == want, r)

    # Custom max via scan_text.
    r = mlc.scan_text("12345\n123456\n", src, max_len=5)
    check("custom max 5 flags only second line",
          lines_of(r) == ["LONG_LINE %s:2:6" % src], lines_of(r))
    r = mlc.scan_text("12345\n", src, max_len=5)
    check("line equal to custom max is clean", r == [], r)

    # Multiple offending lines keep order, numbers and lengths.
    text = "a" * 130 + "\nok\n" + "b" * 121 + "\n" + "c" * 200
    r = mlc.scan_text(text, src)
    check("multiple lines reported in order",
          [(i["line"], i["length"]) for i in r] == [(1, 130), (3, 121), (4, 200)], r)

    # Length counts characters, not bytes.
    r = mlc.scan_text("\u00e9" * 121 + "\n", src)
    check("unicode line counted in characters",
          r and r[0]["length"] == 121, r)
    r = mlc.scan_text("\u00e9" * 120 + "\n", src)
    check("120 unicode chars are clean", r == [], r)

    # Tab counts as one character.
    r = mlc.scan_text("\t" * 121 + "\n", src)
    check("tab counts once", r and r[0]["length"] == 121, r)

    # CR/LF endings are not counted in the length.
    r = mlc.scan_text("x" * 120 + "\r\n" + "x" * 121 + "\r\n", src)
    check("CRLF not counted, content checked",
          lines_of(r) == ["LONG_LINE %s:2:121" % src], lines_of(r))

    # Final line without a newline is checked the same way.
    r = mlc.scan_text("ok\n" + "q" * 121, src)
    check("final long line without newline flagged",
          lines_of(r) == ["LONG_LINE %s:2:121" % src], lines_of(r))
    r = mlc.scan_text("q" * 120, src)
    check("final line at max without newline is clean", r == [], r)

    # parse_args: defaults, --max forms, usage errors.
    check("parse_args default max",
          mlc.parse_args(["a.md"]) == (["a.md"], 120), mlc.parse_args(["a.md"]))
    check("parse_args --max N",
          mlc.parse_args(["--max", "80", "a.md"]) == (["a.md"], 80),
          mlc.parse_args(["--max", "80", "a.md"]))
    check("parse_args --max=N after file",
          mlc.parse_args(["a.md", "--max=100"]) == (["a.md"], 100),
          mlc.parse_args(["a.md", "--max=100"]))
    for bad in ([], ["--max"], ["--max", "abc", "a.md"],
                ["--max", "-1", "a.md"], ["--max=", "a.md"],
                ["--help"], ["a.md", "--x"]):
        check("parse_args rejects %r" % (bad,), mlc.parse_args(bad) is None,
              mlc.parse_args(bad))

    # scan_paths on real temp files.
    ok_path = Path(tmp) / "ok.md"
    bad_path = Path(tmp) / "bad.md"
    ok_path.write_text(clean, encoding="utf-8")
    bad_path.write_text("ok\n" + "w" * 121 + "\n", encoding="utf-8")
    findings, errors = mlc.scan_paths([str(ok_path), str(bad_path)])
    check("scan_paths finds one long line", len(findings) == 1, findings)
    check("scan_paths names the bad file",
          findings and bad_path.name in findings[0]["source"], findings)
    check("scan_paths has no errors", errors == [], errors)
    findings, errors = mlc.scan_paths([str(bad_path)], max_len=200)
    check("scan_paths honours custom max", findings == [], findings)
    findings, errors = mlc.scan_paths([os.path.join(tmp, "missing.md")])
    check("scan_paths reports missing file as error",
          len(errors) == 1 and findings == [], (findings, errors))

    # CLI: clean file exits 0.
    proc = run_cli([str(ok_path)])
    check("CLI exits 0 on clean file", proc.returncode == 0, proc.returncode)
    check("CLI prints ok line on clean file", "ok:" in proc.stdout, proc.stdout)
    check("CLI no traceback on clean file", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: long file exits 1 with the exact line.
    proc = run_cli([str(bad_path)])
    check("CLI exits 1 on long file", proc.returncode == 1, proc.returncode)
    check("CLI prints LONG_LINE line",
          proc.stdout.strip() == "LONG_LINE %s:2:121" % bad_path, proc.stdout)
    check("CLI no traceback on findings", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: --max changes the verdict.
    proc = run_cli(["--max", "121", str(bad_path)])
    check("CLI exits 0 with --max 121", proc.returncode == 0, proc.returncode)
    proc = run_cli(["--max=10", str(bad_path)])
    check("CLI exits 1 with --max=10", proc.returncode == 1, proc.returncode)

    # CLI: usage errors exit 2.
    for args in ([], ["--help"], [str(ok_path), "--x"],
                 ["--max"], ["--max", "abc", str(ok_path)],
                 ["--max", "-1", str(ok_path)]):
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
