#!/usr/bin/env python3
"""Standalone tests for local anchor checking.

Stdlib only, no network, writes only inside a temporary
directory. Run alone in this folder:

    python3 test_anchor.py; echo exit=$?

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


# Slug rule: lowercase, punctuation stripped, spaces to hyphens.
check("slug lowercases, strips punctuation, spaces to hyphens",
      chk.slugify_heading("My Heading!") == "my-heading",
      chk.slugify_heading("My Heading!"))
check("slug strips commas and colons",
      chk.slugify_heading("Hello, World: A Guide") == "hello-world-a-guide",
      chk.slugify_heading("Hello, World: A Guide"))
check("slug keeps hyphens",
      chk.slugify_heading("well-known thing") == "well-known-thing",
      chk.slugify_heading("well-known thing"))

# Heading extraction skips fenced code blocks and closing hashes.
text = "# Top\n" + FENCE + "\n# Not A Heading\n" + FENCE + "\n## My Heading ##\n"
check("heading slugs skip fenced code blocks",
      chk.heading_slugs(text) == {"top", "my-heading"},
      chk.heading_slugs(text))

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    target = write(root, "target.md", "# Intro\n\n## My Heading!\n\nbody\n")
    write(root, "notes.txt", "# Intro\n")

    # Valid fragment: no missing, no anchor-missing.
    ok = write(root, "ok.md", "[a](target.md#my-heading)\n[b](target.md#intro)\n")
    miss, anch = chk.scan_text_full(ok.read_text(encoding="utf-8"), str(ok))
    check("valid anchors give no MISSING", miss == [], miss)
    check("valid anchors give no ANCHOR_MISSING", anch == [], anch)

    # Case-insensitive heading text still slugs to the fragment.
    case = write(root, "case.md", "[a](target.md#my-heading)\n")
    _, anch = chk.scan_text_full(case.read_text(encoding="utf-8"), str(case))
    check("fragment matching slugified heading passes", anch == [], anch)

    # Missing fragment: one ANCHOR_MISSING entry, no MISSING.
    bad = write(root, "bad.md", "[a](target.md#nope)\n")
    miss, anch = chk.scan_text_full(bad.read_text(encoding="utf-8"), str(bad))
    check("missing anchor gives no MISSING", miss == [], miss)
    check("missing anchor gives one ANCHOR_MISSING", len(anch) == 1, anch)
    check("anchor entry carries line and target",
          anch and anch[0]["line"] == 1 and anch[0]["target"] == "target.md#nope",
          anch)
    check("anchor line format is one per line",
          anch and chk.format_anchor_missing(anch[0])
          == "ANCHOR_MISSING %s:1: target.md#nope" % bad, anch)

    # scan_text still returns missing targets only (existing behavior).
    check("scan_text returns no entries for fragment-only anchor problems",
          chk.scan_text(bad.read_text(encoding="utf-8"), str(bad)) == [],
          chk.scan_text(bad.read_text(encoding="utf-8"), str(bad)))

    # Missing file still reports MISSING only, never ANCHOR_MISSING.
    gone = write(root, "gone.md", "[a](ghost.md#intro)\n")
    miss, anch = chk.scan_text_full(gone.read_text(encoding="utf-8"), str(gone))
    check("missing file with fragment still gives one MISSING", len(miss) == 1, miss)
    check("missing file with fragment gives no ANCHOR_MISSING", anch == [], anch)

    # Non-.md targets are not anchor-checked.
    txt = write(root, "txt.md", "[a](notes.txt#nope)\n")
    miss, anch = chk.scan_text_full(txt.read_text(encoding="utf-8"), str(txt))
    check("fragment on non-markdown target is not anchor-checked",
          miss == [] and anch == [], (miss, anch))

    # Query plus fragment, and URL-decoded fragment.
    mixed = write(root, "mixed.md", "[a](target.md?v=1#intro)\n[b](target.md#my%2Dheading)\n")
    miss, anch = chk.scan_text_full(mixed.read_text(encoding="utf-8"), str(mixed))
    check("query plus fragment resolves", miss == [], miss)
    check("URL-decoded fragment matches slug", anch == [], anch)

    # Subdirectory target anchors are checked the same way.
    write(root, "sub/deep.md", "## Deep Section\n")
    deep = write(root, "deep.md", "[a](sub/deep.md#deep-section)\n[c](sub/deep.md#missing)\n")
    miss, anch = chk.scan_text_full(deep.read_text(encoding="utf-8"), str(deep))
    check("subdir valid anchor passes, bad anchor flagged once",
          miss == [] and len(anch) == 1 and anch[0]["target"] == "sub/deep.md#missing",
          (miss, anch))

    # CLI: exit 0 on valid anchors, no traceback.
    proc = run_cli(str(ok))
    check("CLI exits 0 on valid anchors", proc.returncode == 0, proc.returncode)
    check("CLI no traceback on anchor ok", "Traceback" not in proc.stdout + proc.stderr,
          proc.stdout + proc.stderr)

    # CLI: exit 1 with one ANCHOR_MISSING line, no traceback.
    proc = run_cli(str(bad))
    lines = [l for l in proc.stdout.splitlines() if l.startswith("ANCHOR_MISSING ")]
    check("CLI exits 1 on missing anchor", proc.returncode == 1, proc.returncode)
    check("CLI prints one ANCHOR_MISSING line", len(lines) == 1, proc.stdout)
    check("CLI no traceback on missing anchor",
          "Traceback" not in proc.stdout + proc.stderr, proc.stdout + proc.stderr)

    # CLI: MISSING and ANCHOR_MISSING together still exit 1.
    proc = run_cli(str(gone), str(bad))
    check("CLI exits 1 with MISSING and ANCHOR_MISSING together",
          proc.returncode == 1 and "MISSING " in proc.stdout
          and "ANCHOR_MISSING " in proc.stdout, proc.stdout)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
