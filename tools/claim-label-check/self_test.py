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
import claim_label_check as c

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
        # Clean file: every claim has label + source same line.
        clean = td / "clean.md"
        clean.write_text(
            "# Notes\n\n"
            "The version is 1.2. FACT source: saved read 2026-12-03\n"
            "Cost is 42. DERIVED source: arithmetic on saved read\n"
            "- The total is 7. UNKNOWN source: not yet checked\n"
            "~~~\n"
            "The version is 9.9 (code, not a claim)\n"
            "~~~\n", encoding="utf-8")
        r = c.scan_file(str(clean))
        check(r["error"] is None and r["claim_lines"] == 3, "clean: 3 claim lines counted")
        check(r["labelled"] == 3 and r["unlabeled_count"] == 0, "clean: all labelled, none unlabeled")
        # Unlabeled file: line numbers reported, exit 1.
        dirty = td / "dirty.md"
        dirty.write_text(
            "# Title\n"
            "The commit is abc123.\n"
            "It is ready. FACT\n"
            "Total is 5. source: nowhere recorded\n"
            "All good. FACT source: checked\n", encoding="utf-8")
        r = c.scan_file(str(dirty))
        check(r["claim_lines"] == 4 and r["labelled"] == 1, "dirty: counts")
        check([u["line"] for u in r["unlabeled"]] == [2, 3, 4], "dirty: unlabeled line numbers 2,3,4")
        check(r["unlabeled"][0]["missing"] == ["label", "source"], "dirty: line 2 missing both")
        check(r["unlabeled"][1]["missing"] == ["source"], "dirty: line 3 label without source flagged")
        check(r["unlabeled"][2]["missing"] == ["label"], "dirty: line 4 source without label flagged")
        out = c.format_result(r)
        check("line 2:" in out and "line 4:" in out, "format: line numbers in output")
        # Non-claims ignored: blank, heading, fragment, rule, separator.
        r = c.scan_text("# Heading is 5\n\nTODO list\n---\n| --- |\n")
        check(r["claim_lines"] == 0 and r["unlabeled_count"] == 0, "non-claims: exempt lines ignored")
        # Sentence ending in period counts even without verb/digit.
        r = c.scan_text("Ready now.\n")
        check(r["claim_lines"] == 1, "period-ending sentence counts as claim")
        # Sentence whose period precedes a trailing label also counts.
        r = c.scan_text("All good. FACT source: checked\n")
        check(r["claim_lines"] == 1 and r["labelled"] == 1, "period before label counts as claim")
        # Fence handling: unterminated fence exempts rest.
        r = c.scan_text("~~~\nThe version is 9.9.\n")
        check(r["claim_lines"] == 0, "unterminated fence: contents exempt")
        # Label matching is whole-word: FACTORY is not FACT.
        r = c.scan_text("The factory is 3. FACTORY source: x\n")
        check(r["unlabeled_count"] == 1, "whole-word: FACTORY does not count as FACT")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(clean)])
        check(rc == 0 and "unlabeled: 0" in out, "CLI clean exits 0")
        rc, out = cli([str(dirty)])
        check(rc == 1 and "line 2:" in out, "CLI dirty exits 1 with line numbers")
        rc, out = cli(["--json", str(dirty)])
        check(rc == 1 and json.loads(out)["unlabeled_count"] == 3, "CLI --json parses, count 3")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "missing.md")])
        check(rc == 1 and "error:" in out, "CLI unreadable file exits 1, not clean")
        # scan_text rejects non-text input.
        try:
            c.scan_text(None)
            check(False, "non-text input raises ValueError")
        except ValueError:
            check(True, "non-text input raises ValueError")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
