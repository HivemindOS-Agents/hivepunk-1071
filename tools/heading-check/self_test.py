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
import heading_check as c

CHECKS = 0
PASSED = 0
FENCE = chr(96) * 3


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
        # Clean: H1, H2, H3, back to H2, closed heading.
        clean = td / "GOOD.md"
        clean.write_text("# Title\n\n## A\n\n### A1\n\n## B ##\n\nText.\n", encoding="utf-8")
        r = c.check_file(str(clean))
        check(r["error"] is None and r["issue_count"] == 0 and r["headings_checked"] == 4, "clean: 4 headings, no issues")
        # Level skip H1 -> H3 at line 3.
        skip = td / "SKIP.md"
        skip.write_text("# T\n\n### Deep\n", encoding="utf-8")
        r = c.check_file(str(skip))
        check(r["issue_count"] == 1 and r["issues"][0]["type"] == "level_skip" and r["issues"][0]["line"] == 3, "skip: H1->H3 at line 3")
        # Multiple H1: extra reported at its line.
        multi = td / "MULTI.md"
        multi.write_text("# One\n\n## A\n\n# Two\n\n# Three\n", encoding="utf-8")
        r = c.check_file(str(multi))
        types = [(i["type"], i["line"]) for i in r["issues"]]
        check(r["issue_count"] == 2 and types == [("multiple_h1", 5), ("multiple_h1", 7)], "multiple H1: extras at lines 5 and 7")
        # Missing H1: document starting at H2.
        noh1 = td / "NOH1.md"
        noh1.write_text("## Sub first\n\n### Child\n", encoding="utf-8")
        r = c.check_file(str(noh1))
        check(r["issue_count"] == 1 and r["issues"][0]["type"] == "missing_h1", "missing H1 reported, no false level_skip")
        # Empty headings: bare #, and ## with only spaces/closing.
        empty = td / "EMPTY.md"
        empty.write_text("# Title\n\n#\n\n##   ##\n", encoding="utf-8")
        r = c.check_file(str(empty))
        types = [(i["type"], i["line"]) for i in r["issues"]]
        check(types == [("empty_heading", 3), ("multiple_h1", 3), ("empty_heading", 5)], "empty headings at lines 3 and 5 (+extra H1)")
        # Non-headings are not headings: #NoSpace, 7 hashes, 4-space indent.
        r = c.check_text("# Title\n\n#NoSpace\n\n####### Too many\n\n    # Indented code\n", )
        check(r["headings_checked"] == 1 and r["issue_count"] == 0, "non-headings ignored")
        # Fenced code exemption: fake headings inside fences ignored.
        fenced = td / "FENCED.md"
        fenced.write_text("# Real\n\n" + FENCE + "\n# Fake\n#### Fake deep\n" + FENCE + "\n\n## Real sub\n", encoding="utf-8")
        r = c.check_file(str(fenced))
        check(r["headings_checked"] == 2 and r["issue_count"] == 0, "fenced code headings ignored")
        # extract_headings content and non-text rejection.
        hs = c.extract_headings("# A\ntext\n## B\n")
        check(hs == [{"line": 1, "level": 1, "text": "A"}, {"line": 3, "level": 2, "text": "B"}], "extract_headings: line/level/text")
        try:
            c.extract_headings(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
        # Empty document: missing H1.
        r = c.check_text("")
        check(r["headings_checked"] == 0 and r["issues"][0]["type"] == "missing_h1", "empty document: missing H1")
        # format_result shows line numbers.
        out = c.format_result(c.check_file(str(skip)))
        check("line 3: level_skip:" in out and "headings_checked: 2" in out, "format: broken line in output")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and "issues: 0" in out, "CLI clean exits 0")
        rc, out = cli([str(skip)])
        check(rc == 1 and "line 3:" in out, "CLI issues exits 1 with line numbers")
        rc, out = cli(["--json", str(multi)])
        check(rc == 1 and json.loads(out)["issue_count"] == 2, "CLI --json parses, count 2")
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
