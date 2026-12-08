#!/usr/bin/env python3
"""Standalone test for FENCE_UNCLOSED detection.

Stdlib only, no network. Creates fixtures in a temporary
directory at run time, imports only md_fence_check from
this folder. Run alone here:

    python3 test_unclosed.py; echo exit=$?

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
    return [mfc.format_unclosed(i) for i in result]


with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "note.md")

    # Closed fences, tagged or not, are never unclosed.
    r = mfc.find_unclosed_fences(F + "python\nx\n" + F + "\n", src)
    check("closed tagged backtick fence is not unclosed", r == [], r)
    r = mfc.find_unclosed_fences(F + "\nx\n" + F + "\n" + T + "sh\ny\n" + T + "\n", src)
    check("closed fences are not unclosed", r == [], r)

    # Unclosed tagged backtick fence, at its opening line.
    r = mfc.find_unclosed_fences("intro\n" + F + "python\ncode\n", src)
    check("unclosed tagged backtick fence reported once", len(r) == 1, r)
    check("unclosed fence at opening line 2", r and r[0]["line"] == 2, r)
    check("format is FENCE_UNCLOSED <source>:<line>",
          lines_of(r) == ["FENCE_UNCLOSED %s:2" % src], lines_of(r))

    # Unclosed untagged tilde fence.
    r = mfc.find_unclosed_fences(T + "\ncode\n", src)
    check("unclosed untagged tilde fence at line 1",
          lines_of(r) == ["FENCE_UNCLOSED %s:1" % src], lines_of(r))

    # Other-character run inside a block does not close it.
    r = mfc.find_unclosed_fences(F + "python\n" + T + "\nstill open\n", src)
    check("tilde run does not close backtick fence", len(r) == 1, r)
    r = mfc.find_unclosed_fences(T + "python\n" + F + "\nstill open\n", src)
    check("backtick run does not close tilde fence", len(r) == 1, r)

    # Longer opening run still needs a matching close.
    r = mfc.find_unclosed_fences("`" * 5 + "python\nx\n", src)
    check("5-backtick unclosed fence reported once", len(r) == 1, r)
    r = mfc.find_unclosed_fences("`" * 5 + "python\nx\n" + F + "\n", src)
    check("5-backtick opening closed by 3-backtick run", r == [], r)

    # Closed block followed by unclosed block: opening line of second.
    text = F + "python\nx\n" + F + "\nmid\n" + T + "sh\ny\n"
    r = mfc.find_unclosed_fences(text, src)
    check("only the trailing unclosed fence is reported",
          lines_of(r) == ["FENCE_UNCLOSED %s:6" % src], lines_of(r))

    # No fences at all.
    r = mfc.find_unclosed_fences("plain text\n" + F[:2] + " nope\n", src)
    check("text without fences is not unclosed", r == [], r)

    # scan_text() preservation: unterminated untagged fence
    # still yields exactly one FENCE_NO_LANGUAGE entry.
    r = mfc.scan_text(F + "\nnever closed\n", src)
    check("scan_text keeps one entry for unterminated untagged",
          len(r) == 1, r)
    check("scan_text entry is FENCE_NO_LANGUAGE",
          r and mfc.format_finding(r[0]) == "FENCE_NO_LANGUAGE %s:1" % src, r)
    # ...and scan_paths() still returns (findings, errors).
    p = Path(tmp) / "open.md"
    p.write_text(F + "python\ncode\n", encoding="utf-8")
    findings, errors = mfc.scan_paths([str(p)])
    check("scan_paths unchanged for tagged unclosed file",
          findings == [] and errors == [], (findings, errors))
    findings, unclosed, errors = mfc.scan_paths_full([str(p)])
    check("scan_paths_full reports the unclosed fence",
          len(unclosed) == 1 and findings == [] and errors == [],
          (findings, unclosed, errors))

    # CLI: unclosed file exits 1 with the exact line.
    proc = run_cli([str(p)])
    check("CLI exits 1 on unclosed file", proc.returncode == 1, proc.returncode)
    check("CLI prints FENCE_UNCLOSED line",
          proc.stdout.strip() == "FENCE_UNCLOSED %s:1" % p, proc.stdout)
    check("CLI no traceback on unclosed file", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: unclosed untagged file reports both lines, exit 1.
    q = Path(tmp) / "both.md"
    q.write_text(F + "\ncode\n", encoding="utf-8")
    proc = run_cli([str(q)])
    check("CLI exits 1 on unclosed untagged file", proc.returncode == 1, proc.returncode)
    check("CLI prints FENCE_NO_LANGUAGE line", "FENCE_NO_LANGUAGE %s:1" % q in proc.stdout, proc.stdout)
    check("CLI prints FENCE_UNCLOSED line too", "FENCE_UNCLOSED %s:1" % q in proc.stdout, proc.stdout)
    check("CLI no traceback on both lines", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: closed tagged file still exits 0.
    ok = Path(tmp) / "ok.md"
    ok.write_text(F + "python\nx\n" + F + "\n", encoding="utf-8")
    proc = run_cli([str(ok)])
    check("CLI exits 0 on closed tagged file", proc.returncode == 0, proc.returncode)
    check("CLI prints ok line on closed tagged file", "ok:" in proc.stdout, proc.stdout)
    check("CLI no traceback on closed tagged file", "Traceback" not in proc.stderr, proc.stderr)

    # CLI: usage error still exits 2, no traceback.
    proc = run_cli([])
    check("CLI exits 2 with no args", proc.returncode == 2, proc.returncode)
    check("CLI prints usage with no args", "usage:" in proc.stdout, proc.stdout)
    check("CLI no traceback with no args", "Traceback" not in proc.stderr, proc.stderr)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
