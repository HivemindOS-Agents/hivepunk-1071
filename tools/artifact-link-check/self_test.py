#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp dirs only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifact_link_check as c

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


def statuses(report):
    return [e["status"] for e in report["entries"]]


def main():
    check(c.url_is_malformed("https://example.com/x") is None, "well-formed https URL accepted")
    check(c.url_is_malformed("http://") is not None, "URL with no host is malformed")
    check(c.url_is_malformed("https://example.com:bad/x") is not None, "URL with bad port is malformed")
    check(c.url_is_malformed("https://exa mple.com/x") is not None, "URL with space is malformed")
    check(c.classify_target("#section", ".")[0] == c.OK, "anchor-only link ignored as ok")
    check(c.classify_target("mailto:a@example.com", ".")[0] == c.OK, "mailto ignored as ok")
    check(c.classify_target("", ".")[0] == c.EMPTY, "empty target classified empty")
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        (base / "real.md").write_text("hi\n")
        (base / "sub dir").mkdir()
        (base / "sub dir" / "spaced.md").write_text("hi\n")
        text = "\n".join([
            "# Artifacts",
            "- [real](real.md)",
            "- [gone](gone.md)",
            "- [site](https://example.com/ok)",
            "- [bad](https://)",
            "- [anchor](#top)",
            "- []()",
            "- ",
            "- [](real.md)",
            "bare https://example.org/bare",
            "- plain was plain.md",
            "- plain ok was sub%20dir/spaced.md",
            "- [frag](real.md#sec)",
            "plain prose with no links",
        ])
        report = c.parse_text(text, base)
        st = statuses(report)
        check(st.count(c.OK) == 6, "ok entries counted (real, site, anchor, bare, plain-ok, frag)")
        check(st.count(c.MISSING) == 2, "missing entries counted (gone, plain.md)")
        check(st.count(c.MALFORMED) == 1, "malformed entries counted")
        check(st.count(c.EMPTY) == 3, "empty entries counted ([](), empty bullet, empty text)")
        check(report["total"] == 12, "total entry count")
        check(report["clean"] is False, "report not clean when issues present")
        clean_text = "- [real](real.md)\n- https://example.com/\n"
        clean = c.parse_text(clean_text, base)
        check(clean["clean"] is True and clean["total"] == 2, "all-good artifacts report clean")
        check("UNTESTED" in c.format_report(clean), "report marks live data UNTESTED")
        check("verdict: CLEAN" in c.format_report(clean), "text report shows CLEAN verdict")
        check("verdict: ISSUES" in c.format_report(report), "text report shows ISSUES verdict")
        art = base / "ARTIFACTS.md"
        art.write_text(clean_text)
        check(c.main([str(art)]) == 0, "CLI exits 0 on clean file")
        art.write_text(text)
        check(c.main([str(art)]) == 1, "CLI exits 1 on issues file")
        check(c.main([str(base / "nope.md")]) == 2, "CLI exits 2 on unreadable file")
        art.write_text(clean_text)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = c.main(["--json", str(art)])
        parsed = json.loads(buf.getvalue())
        check(rc == 0 and parsed["clean"] is True and parsed["total"] == 2, "--json parses with clean report")
        check(c.check_file(base / "nope.md")[0] is None, "unreadable file gives no report, no crash")
    check(c.main([]) == 2, "CLI exits 2 without a file")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
