#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import texel_skills_check as c

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def codes(r):
    return [f["code"] for f in r["findings"]]


OK = (
    "# TEXEL SKILLS\n\n"
    "- pixel-art | https://example.com/texel-pixel-art | texel-pixel-art | python3 self_test.py | 12/12 passed\n"
    "- shader-basics | https://example.com/texel-shader-basics | texel-shader-basics-2 | python3 self_test.py | 9/9 passed\n"
    "- sprite-tile | https://example.com/texel-sprite-tile | texel-sprite-tile | python3 self_test.py | 7/7 passed\n"
)

BAD = (
    "# TEXEL SKILLS\n\n"
    "- pixel-art | https://example.com/texel-pixel-art | texel-pixel-art | python3 self_test.py\n"
    "- broken-entry\n"
)


def write_file(folder, text, name):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok file ---
        ok_path = write_file(td, OK, "ok.md")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["total_entries"] == 3,
              "ok file passes with 3 entries")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"] == {"total_entries": 3,
                               "by_code": {"MALFORMED": 0, "MISSING_ENTRIES": 0, "MISSING_NAME": 0,
                                           "MISSING_URL": 0, "MISSING_TEXEL_ID": 0,
                                           "MISSING_VERIFICATION": 0, "MISSING_SELFTEST": 0}},
              "summary on ok file is total_entries 3, zero codes")
        parsed = c.parse_skills(OK)
        check(len(parsed["entries"]) == 3 and parsed["entries"][0]["parts"][2] == "texel-pixel-art",
              "parse reads texel id field")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_entries: 3" in txt and "MISSING_URL: 0" in txt
              and "MISSING_TEXEL_ID: 0" in txt and "ok: true" in txt,
              "CLI --summary on ok file prints totals and zero counts")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_entries: 3" in txt, "CLI --summary after path works")
        # --- bad file ---
        bad_path = write_file(td, BAD, "bad.md")
        r = c.check_file(bad_path)
        check(r["ok"] is False and "MISSING_SELFTEST" in codes(r)
              and "MISSING_URL" in codes(r) and "MISSING_TEXEL_ID" in codes(r)
              and "MISSING_VERIFICATION" in codes(r),
              "bad file is MISSING_SELFTEST, MISSING_URL, MISSING_TEXEL_ID and MISSING_VERIFICATION")
        check(r["summary"]["total_entries"] == 2
              and r["summary"]["by_code"]["MISSING_SELFTEST"] == 2
              and r["summary"]["by_code"]["MISSING_TEXEL_ID"] == 2,
              "summary on bad file counts by finding code and total entries")
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_entries: 2" in txt and "MISSING_SELFTEST: 2" in txt
              and "MISSING_TEXEL_ID: 2" in txt and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad file prints counts, exit 1, no traceback")
        rc, txt = cli(["--summary", str(Path(td) / "missing.md")])
        check(rc == 1 and "total_entries: 0" in txt and "MISSING_FILE" in txt
              and "Traceback" not in txt,
              "CLI --summary missing file exit 1, total 0, no traceback")
        # --- specific codes ---
        r = c.check_text("# TEXEL SKILLS\n\nno entries here\n")
        check(r["ok"] is False and codes(r) == ["MISSING_ENTRIES"],
              "no entries is MISSING_ENTRIES only")
        r = c.check_text("- x | not-a-url | texel-x | python3 self_test.py | passed\n")
        check("MISSING_URL" in codes(r), "non-http URL is MISSING_URL")
        r = c.check_text("-  | https://example.com/x | texel-x | python3 self_test.py | passed\n")
        check("MISSING_NAME" in codes(r), "empty name is MISSING_NAME")
        for bad_id in ("pixel-art", "texel-", "texel-Pixel", "texel--x", "texel-x_y"):
            r = c.check_text("- x | https://example.com/x | " + bad_id + " | python3 self_test.py | passed\n")
            check("MISSING_TEXEL_ID" in codes(r), "bad texel id %r is MISSING_TEXEL_ID" % bad_id)
        r = c.check_text("- x | https://example.com/x | texel-good-1 | python3 self_test.py | passed\n")
        check(r["ok"] is True, "valid texel id passes")
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        # --- usage ---
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args (usage)")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths (usage)")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help (usage)")
        rc, txt = cli(["--summary"])
        check(rc == 2, "CLI exits 2 on --summary alone (usage)")
        rc, txt = cli(["--summary", "--summary", str(ok_path)])
        check(rc == 2, "CLI exits 2 on duplicate --summary (usage)")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
