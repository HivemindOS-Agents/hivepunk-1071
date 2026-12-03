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
import readme_link_check as c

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
        (td / "guide.md").write_text("guide\n", encoding="utf-8")
        (td / "docs").mkdir()
        (td / "docs" / "a.txt").write_text("a\n", encoding="utf-8")
        (td / "my file.md").write_text("spaced\n", encoding="utf-8")
        (td / "img.png").write_bytes(b"x")
        # Clean: relative links, anchor/query stripped,
        # external/anchor-only/absolute ignored, image,
        # angle target, percent-encoding, reference def.
        clean = td / "README.md"
        clean.write_text(
            "# T\n\n"
            "[guide](guide.md) [sub](docs/a.txt#part) "
            "[q](guide.md?raw=1)\n"
            "[ext](https://example.com/x) [mail](mailto:a@b.c) "
            "[anchor](#top) [abs](/etc/x)\n"
            "![img](img.png) [sp](<my%20file.md>)\n"
            "[ref]: guide.md\n"
            "Use [ref] here.\n", encoding="utf-8")
        r = c.check_file(str(clean))
        check(r["error"] is None and r["broken_count"] == 0, "clean: no broken links")
        check(r["links_checked"] == 6, "clean: 6 relative links checked, others ignored")
        # Broken: line numbers and targets reported.
        dirty = td / "BAD.md"
        dirty.write_text(
            "# T\n"
            "[ok](guide.md)\n"
            "[missing](nope.md) and [also](docs/no.txt)\n"
            "[gone][x]\n\n"
            "[x]: missing2.md\n", encoding="utf-8")
        r = c.check_file(str(dirty))
        check(r["links_checked"] == 4 and r["broken_count"] == 3, "dirty: counts 4 checked, 3 broken")
        check([b["line"] for b in r["broken"]] == [3, 3, 6], "dirty: broken line numbers 3,3,6")
        check(r["broken"][0]["path"] == "nope.md", "dirty: first broken path")
        out = c.format_result(r)
        check("line 3: broken link: nope.md" in out, "format: broken line in output")
        check("links_checked: 4" in out, "format: counts in output")
        # extract_links rejects non-text.
        try:
            c.extract_links(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # No links at all is clean.
        r = c.check_text("# Only a heading\nPlain text.\n", str(td))
        check(r["links_checked"] == 0 and r["broken_count"] == 0, "no links: clean")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and "broken: 0" in out, "CLI clean exits 0")
        rc, out = cli([str(dirty)])
        check(rc == 1 and "line 3:" in out, "CLI broken exits 1 with line numbers")
        rc, out = cli(["--json", str(dirty)])
        check(rc == 1 and json.loads(out)["broken_count"] == 3, "CLI --json parses, count 3")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "missing.md")])
        check(rc == 1 and "error:" in out, "CLI unreadable file exits 1, not clean")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
