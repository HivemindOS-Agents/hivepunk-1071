#!/usr/bin/env python3
"""Standalone self-test for md_fence_check.

Stdlib only, no network. Creates fixtures in a temporary
directory at run time, imports only md_fence_check from
this folder. Run alone here:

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

import md_fence_check as mfc

F = "`" * 3
T = "~" * 3
CHECKS = []


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


def run_cli(args):
    here = os.path.dirname(os.path.abspath(__file__))
    proc = subprocess.run(
        [sys.executable, os.path.join(here, "md_fence_check.py")] + args,
        capture_output=True, text=True)
    return proc


def lines_of(result):
    return [mfc.format_finding(i) for i in result]


with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "note.md")

    # Clean: tagged backtick and tilde fences, closing fences.
    clean = F + "python\nprint(1)\n" + F + "\n" + T + "sh\necho hi\n" + T + "\n"
    r = mfc.scan_text(clean, src)
    check("tagged fences are clean", r == [], r)
    check("clean format produces no lines", lines_of(r) == [], lines_of(r))

    # Untagged backtick fence on its opening line.
    r = mfc.scan_text("intro\n" + F + "\ncode\n" + F + "\n", src)
    check("untagged backtick fence reported once", len(r) == 1, r)
    check("untagged backtick fence at line 2", r and r[0]["line"] == 2, r)
    check("format is FENCE_NO_LANGUAGE <source>:<line>",
          lines_of(r) == ["FENCE_NO_LANGUAGE %s:2" % src], lines_of(r))

    # Untagged tilde fence; whitespace-only info counts as untagged.
    r = mfc.scan_text(T + "   \ncode\n" + T + "\n", src)
    check("whitespace-only tilde fence reported at line 1",
          lines_of(r) == ["FENCE_NO_LANGUAGE %s:1" % src], lines_of(r))

    # Multiple untagged fences keep order and line numbers.
    text = F + "\nx\n" + F + "\nmid\n" + T + "\ny\n" + T + "\n"
    r = mfc.scan_text(text, src)
    check("multiple untagged fences reported in order",
          [i["line"] for i in r] == [1, 5], r)

    # Info text after the language still counts as tagged.
    r = mfc.scan_text(F + "python linenos\nx\n" + F + "\n", src)
    check("fence with info text is tagged", r == [], r)

    # Longer opening run, still untagged, closed by same char.
    r = mfc.scan_text("`" * 5 + "\nx\n" + F + "\n", src)
    check("5-backtick opening reported once", len(r) == 1, r)

    # Other-character fence inside a block does not close it.
    text = F + "python\n" + T + "\nstill code\n" + T + "\n" + F + "\n"
    r = mfc.scan_text(text, src)
    check("tilde run inside backtick block ignored", r == [], r)
    text = F + "\n" + T + "\n" + F + "\n"
    r = mfc.scan_text(text, src)
    check("untagged block with tilde inside reported once", len(r) == 1, r)

    # Unterminated untagged fence runs to EOF, reported once.
    r = mfc.scan_text(F + "\nnever closed\n", src)
    check("unterminated untagged fence reported once", len(r) == 1, r)

    # Inline backticks and a 2-backtick run are not fences.
    r = mfc.scan_text("text " + F + " inline\n" + "`" * 2 + "\n", src)
    check("inline/short backticks are not fences", r == [], r)

    # Tagged fence nested example stays clean.
    r = mfc.scan_text(F + "md\n" + T + "\n" + T + "\n" + F + "\n", src)
    check("tagged block containing tilde lines is clean", r == [], r)

    # scan_paths on real temp files.
    ok_path = Path(tmp) / "ok.md"
    bad_path = Path(tmp) / "bad.md"
    ok_path.write_text(clean, encoding="utf-8")
    bad_path.write_text(F + "\ncode\n" + F + "\n", encoding="utf-8")
    findings, errors = mfc.scan_paths([str(ok_path), str(bad_path)])
    check("scan_paths finds one untagged fence", len(findings) == 1, findings)
    check("scan_paths names the bad file", findings and bad_path.name in findings[0]["source"], findings)
    check("scan_paths has no errors", errors == [], errors)
    findings, errors = mfc.scan_paths([os.path.join(tmp, "missing.md")])
    check("scan_paths reports missing file as error", len(errors) == 1 and findings == [], (findings, errors))

    # CLI: clean file exits 0.
    proc = run_cli([str(ok_path)])
    check("CLI exits 0 on clean file", proc.returncode == 0, proc.returncode)
    check("CLI prints ok line on clean file", "ok:" in proc.stdout, proc.stdout)
    check("CLI no traceback on clean file", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: untagged file exits 1 with the exact line.
    proc = run_cli([str(bad_path)])
    check("CLI exits 1 on untagged file", proc.returncode == 1, proc.returncode)
    check("CLI prints FENCE_NO_LANGUAGE line",
          proc.stdout.strip() == "FENCE_NO_LANGUAGE %s:1" % bad_path, proc.stdout)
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
