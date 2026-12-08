#!/usr/bin/env python3
"""Standalone tests for md_local_link_check.

Stdlib only, no network, writes only inside a temporary
directory. Run alone in this folder:

    python3 self_test.py; echo exit=$?

Exits 0 only when every check passes, otherwise 1.
Status when written: UNRUN (no pass claimed).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import md_local_link_check as chk

CHECKS = []
FENCE = "`" * 3


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def run_cli(*args):
    proc = subprocess.run(
        [sys.executable, str(HERE / "md_local_link_check.py")] + list(args),
        capture_output=True, text=True, timeout=30)
    return proc


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    write(root, "b.md", "# b\n")
    write(root, "sub/c.md", "# c\n")
    write(root, "my file.md", "# spaced\n")
    write(root, "img.png", "png-bytes")

    # Extraction: order, line numbers, angle brackets, titles.
    text = "# t\n[a](b.md) and [c](sub/c.md)\n[x](<my file.md> \"t\")\n"
    links = chk.extract_links(text)
    check("extracts links in order with line numbers",
          links == [(2, "b.md"), (2, "sub/c.md"), (3, "my file.md")], links)

    # Images are extracted too.
    check("extracts image targets",
          chk.extract_links("![alt](img.png)") == [(1, "img.png")],
          chk.extract_links("![alt](img.png)"))

    # Fenced code blocks are skipped.
    fenced = FENCE + "\n[no](missing.md)\n" + FENCE + "\n[yes](b.md)\n"
    check("skips links inside fenced code blocks",
          chk.extract_links(fenced) == [(4, "b.md")], chk.extract_links(fenced))

    # Ignored targets.
    for target in ("https://example.com/x", "http://example.com",
                   "mailto:a@example.com", "//example.com/x", "#anchor", ""):
        check("ignores non-local target %r" % target,
              not chk.is_local_relative(target), target)
    check("keeps plain relative target", chk.is_local_relative("sub/c.md"))
    check("keeps dot-relative target", chk.is_local_relative("./b.md"))
    check("keeps parent-relative target", chk.is_local_relative("../b.md"))

    # URL-decoding and fragment stripping during resolution.
    write(root, "enc.md", "[s](my%20file.md#part)\n")
    check("decodes %20 and strips fragment when resolving",
          chk.scan_text("[s](my%20file.md#part)\n", str(root / "enc.md")) == [],
          chk.scan_text("[s](my%20file.md#part)\n", str(root / "enc.md")))

    # All-resolve file gives no missing entries.
    ok = write(root, "ok.md", "[b](b.md)\n[c](sub/c.md)\n[dir](sub)\n[i](img.png)\n")
    check("all-resolve file has no missing targets",
          chk.scan_text(ok.read_text(encoding="utf-8"), str(ok)) == [],
          chk.scan_text(ok.read_text(encoding="utf-8"), str(ok)))

    # Missing target: exactly one dict per missing link.
    bad = write(root, "bad.md", "[x](nope.md)\n[y](../outside.md)\n")
    miss = chk.scan_text(bad.read_text(encoding="utf-8"), str(bad))
    check("missing file reports one entry per missing target", len(miss) == 2, miss)
    check("missing entry carries line and target",
          miss[0]["line"] == 1 and miss[0]["target"] == "nope.md", miss)
    check("missing line format is one per line",
          chk.format_missing(miss[0]) == "MISSING %s:1: nope.md" % bad, miss)

    # CLI: exit 0 on ok file, with no traceback.
    proc = run_cli(str(ok))
    check("CLI exits 0 on all-resolve file", proc.returncode == 0, proc.returncode)
    check("CLI ok output on exit 0", "ok:" in proc.stdout, proc.stdout)
    check("CLI no traceback on exit 0", "Traceback" not in proc.stdout + proc.stderr,
          proc.stdout + proc.stderr)

    # CLI: exit 1 on missing target, one MISSING line.
    proc = run_cli(str(bad))
    lines = [l for l in proc.stdout.splitlines() if l.startswith("MISSING ")]
    check("CLI exits 1 on missing target", proc.returncode == 1, proc.returncode)
    check("CLI prints one MISSING line per missing target", len(lines) == 2, proc.stdout)
    check("CLI no traceback on exit 1", "Traceback" not in proc.stdout + proc.stderr,
          proc.stdout + proc.stderr)

    # CLI: exit 1 on missing input file, no traceback.
    proc = run_cli(str(root / "ghost.md"))
    check("CLI exits 1 on missing input file", proc.returncode == 1, proc.returncode)
    check("CLI prints ERROR on missing input file", "ERROR" in proc.stdout, proc.stdout)
    check("CLI no traceback on missing input", "Traceback" not in proc.stdout + proc.stderr,
          proc.stdout + proc.stderr)

    # CLI: exit 2 on no args / option-like arg, no traceback.
    for args in ((), ("--help",), (str(ok), str(bad), "--x")):
        proc = run_cli(*args)
        check("CLI exits 2 on usage error %r" % (args,), proc.returncode == 2, proc.returncode)
        check("CLI prints usage on exit 2", chk.USAGE in proc.stdout, proc.stdout)
        check("CLI no traceback on exit 2", "Traceback" not in proc.stdout + proc.stderr,
              proc.stdout + proc.stderr)

    # CLI: scans several files in one run.
    proc = run_cli(str(ok), str(bad))
    check("CLI exits 1 when any of several files has a missing target",
          proc.returncode == 1, proc.returncode)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
