#!/usr/bin/env python3
"""Standalone tests for DUPLICATE_LINK detection.

Stdlib only, no network, writes only inside a temporary
directory. Run alone in this folder:

    python3 test_duplicate_link.py; echo exit=$?

Exits 0 only when every check passes, otherwise 1.
Status when written: UNRUN (no pass claimed).
"""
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
    write(root, "c.md", "# c\n")
    write(root, "my file.md", "# spaced\n")

    # Exact duplicate: one finding naming target and count 2.
    dup = write(root, "dup.md", "[a](b.md)\n[b](b.md)\n")
    dups = chk.find_duplicate_links(dup.read_text(encoding="utf-8"), str(dup))
    check("exact duplicate gives one finding", len(dups) == 1, dups)
    check("exact duplicate names count 2",
          dups and dups[0]["count"] == 2, dups)
    check("exact duplicate names resolved target",
          dups and dups[0]["target"] == str((root / "b.md").resolve()), dups)
    check("exact duplicate line format",
          dups and chk.format_duplicate_link(dups[0])
          == "DUPLICATE_LINK %s: %s count=2" % (dup, (root / "b.md").resolve()),
          dups)

    # Variants normalise to the same resolved path.
    variants = write(root, "variants.md",
                     "[a](b.md)\n[b](./b.md)\n[c](b.md#top)\n[d](b.md?v=1)\n")
    dups = chk.find_duplicate_links(
        variants.read_text(encoding="utf-8"), str(variants))
    check("dot/fragment/query variants give one finding", len(dups) == 1, dups)
    check("dot/fragment/query variants give count 4",
          dups and dups[0]["count"] == 4, dups)

    # URL-decoded and raw spaced forms coincide.
    spaced = write(root, "spaced.md",
                   "[a](my%20file.md)\n[b](<my file.md>)\n")
    dups = chk.find_duplicate_links(
        spaced.read_text(encoding="utf-8"), str(spaced))
    check("URL-decoded and raw spaced targets coincide",
          len(dups) == 1 and dups[0]["count"] == 2
          and dups[0]["target"] == str((root / "my file.md").resolve()), dups)

    # Distinct targets are not flagged.
    distinct = write(root, "distinct.md", "[a](b.md)\n[b](c.md)\n")
    check("distinct targets give no duplicates",
          chk.find_duplicate_links(
              distinct.read_text(encoding="utf-8"), str(distinct)) == [],
          chk.find_duplicate_links(
              distinct.read_text(encoding="utf-8"), str(distinct)))

    # Three links to one target: one finding with count 3.
    triple = write(root, "triple.md", "[a](b.md)\n[b](b.md)\n[c](b.md)\n")
    dups = chk.find_duplicate_links(
        triple.read_text(encoding="utf-8"), str(triple))
    check("three links give one finding with count 3",
          len(dups) == 1 and dups[0]["count"] == 3, dups)

    # Duplicates never span files.
    one = write(root, "one.md", "[a](b.md)\n")
    two = write(root, "two.md", "[b](b.md)\n")
    check("same target once in each of two files is not a duplicate",
          chk.find_duplicate_links(one.read_text(encoding="utf-8"), str(one)) == []
          and chk.find_duplicate_links(two.read_text(encoding="utf-8"), str(two)) == [],
          (one, two))
    check("CLI over both files exits 0",
          run_cli(str(one), str(two)).returncode == 0,
          run_cli(str(one), str(two)).stdout)

    # Ignored targets are never counted, even when repeated.
    ignored = write(root, "ignored.md",
                    "[a](https://example.com/x)\n[b](https://example.com/x)\n"
                    "[c](#same)\n[d](#same)\n[e](mailto:a@example.com)\n")
    check("scheme and fragment-only repeats are not duplicates",
          chk.find_duplicate_links(
              ignored.read_text(encoding="utf-8"), str(ignored)) == [],
          chk.find_duplicate_links(
              ignored.read_text(encoding="utf-8"), str(ignored)))

    # Fenced code links are never counted.
    fenced = write(root, "fenced.md",
                   FENCE + "\n[a](b.md)\n" + FENCE + "\n[b](b.md)\n")
    check("fenced-code link does not create a duplicate",
          chk.find_duplicate_links(
              fenced.read_text(encoding="utf-8"), str(fenced)) == [],
          chk.find_duplicate_links(
              fenced.read_text(encoding="utf-8"), str(fenced)))

    # scan_text() behavior preserved: no missing for existing dup.
    check("scan_text returns no missing for existing duplicate target",
          chk.scan_text(dup.read_text(encoding="utf-8"), str(dup)) == [],
          chk.scan_text(dup.read_text(encoding="utf-8"), str(dup)))

    # Duplicated missing target: still MISSING x2 plus one DUPLICATE_LINK.
    gone = write(root, "gone.md", "[a](ghost.md)\n[b](ghost.md)\n")
    check("scan_text still reports each missing duplicate",
          len(chk.scan_text(gone.read_text(encoding="utf-8"), str(gone))) == 2,
          chk.scan_text(gone.read_text(encoding="utf-8"), str(gone)))
    dups = chk.find_duplicate_links(
        gone.read_text(encoding="utf-8"), str(gone))
    check("missing duplicate target still gives one finding",
          len(dups) == 1 and dups[0]["count"] == 2, dups)

    # First-seen order when several targets are duplicated.
    multi = write(root, "multi.md",
                  "[a](c.md)\n[b](b.md)\n[c](c.md)\n[d](b.md)\n")
    dups = chk.find_duplicate_links(
        multi.read_text(encoding="utf-8"), str(multi))
    check("multiple duplicates keep first-seen order",
          len(dups) == 2
          and dups[0]["target"].endswith("c.md")
          and dups[1]["target"].endswith("b.md"), dups)

    # CLI: exit 1 with one DUPLICATE_LINK line, no traceback.
    proc = run_cli(str(dup))
    lines = [l for l in proc.stdout.splitlines() if l.startswith("DUPLICATE_LINK ")]
    check("CLI exits 1 on duplicate link", proc.returncode == 1, proc.returncode)
    check("CLI prints one DUPLICATE_LINK line", len(lines) == 1, proc.stdout)
    check("CLI duplicate line names count", "count=2" in proc.stdout, proc.stdout)
    check("CLI no traceback on duplicate",
          "Traceback" not in proc.stdout + proc.stderr, proc.stdout + proc.stderr)

    # CLI: exit 0 on distinct targets, no traceback.
    proc = run_cli(str(distinct))
    check("CLI exits 0 on distinct targets", proc.returncode == 0, proc.returncode)
    check("CLI no traceback on distinct",
          "Traceback" not in proc.stdout + proc.stderr, proc.stdout + proc.stderr)

    # CLI: MISSING and DUPLICATE_LINK together still exit 1.
    proc = run_cli(str(gone))
    check("CLI exits 1 with MISSING and DUPLICATE_LINK together",
          proc.returncode == 1 and "MISSING " in proc.stdout
          and "DUPLICATE_LINK " in proc.stdout, proc.stdout)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
