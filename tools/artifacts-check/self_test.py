#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifacts_check as c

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
    "# ARTIFACTS\n\n"
    "- alpha\n"
    "  Name: alpha\n"
    "  URL: https://example.com/alpha\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed 19/19\n\n"
    "- beta\n"
    "  URL: https://example.com/beta\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: ok\n"
)

BAD = (
    "# ARTIFACTS\n\n"
    "- alpha\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed\n\n"
    "- beta\n"
    "  URL: https://example.com/beta\n"
    "  Self-test: passed\n\n"
    "- gamma\n"
    "  URL: https://example.com/gamma\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: ran it twice\n"
)

NAMELESS = (
    "# ARTIFACTS\n\n"
    "- \n"
    "  URL: https://example.com/alpha\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed\n"
)


def write_artifacts(folder, text, name):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok ---
        ok_path = write_artifacts(td, OK, "ok.md")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["total_entries"] == 2,
              "ok artifacts pass with 2 entries")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"]["total_entries"] == 2
              and all(v == 0 for v in r["summary"]["by_code"].values()),
              "summary on ok file is total 2 and zero counts")
        entries, gf = c.parse_entries(OK)
        check(len(entries) == 2 and entries[0]["name"] == "alpha"
              and entries[1]["fields"]["url"] == "https://example.com/beta",
              "parse reads entry names and fields")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- summary on ok file ---
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_entries: 2" in txt
              and "MISSING_URL: 0" in txt and "MALFORMED: 0" in txt
              and "MISSING_VERIFICATION: 0" in txt and "MISSING_SELFTEST: 0" in txt
              and "BAD_URL: 0" in txt,
              "CLI --summary on ok file prints total and zero counts")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_entries: 2" in txt, "CLI --summary after path works")
        # --- bad file ---
        bad_path = write_artifacts(td, BAD, "bad.md")
        r = c.check_file(bad_path)
        check(r["ok"] is False and "MISSING_URL" in codes(r)
              and "MISSING_VERIFICATION" in codes(r) and "MALFORMED" in codes(r),
              "bad file is MISSING_URL, MISSING_VERIFICATION and MALFORMED")
        check(r["summary"] == {"total_entries": 3,
                               "by_code": {"MALFORMED": 1, "MISSING_URL": 1, "BAD_URL": 0,
                                           "MISSING_VERIFICATION": 1, "MISSING_SELFTEST": 0}},
              "summary on bad file counts by finding code and total entries")
        # --- summary on bad file ---
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_entries: 3" in txt and "MISSING_URL: 1" in txt
              and "MISSING_VERIFICATION: 1" in txt and "MALFORMED: 1" in txt
              and "BAD_URL: 0" in txt and "MISSING_SELFTEST: 0" in txt
              and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad file prints counts, exit 1, no traceback")
        # summary on missing file still prints total 0, exit 1
        rc, txt = cli(["--summary", str(Path(td) / "missing.md")])
        check(rc == 1 and "total_entries: 0" in txt and "MISSING_FILE" in txt
              and "Traceback" not in txt, "CLI --summary missing file exit 1, total 0, no traceback")
        # --- specific codes ---
        r = c.check_file(write_artifacts(td, NAMELESS, "nameless.md"))
        check(r["ok"] is False and "MALFORMED" in codes(r),
              "nameless entry is MALFORMED")
        r = c.check_text("- x\n  URL: ftp://example.com\n  Verification: v\n  Self-test: passed\n")
        check("BAD_URL" in codes(r), "non-http URL is BAD_URL")
        r = c.check_text("- x\n  URL: https://example.com\n  Verification: v\n")
        check(codes(r) == ["MISSING_SELFTEST"], "missing self-test is MISSING_SELFTEST")
        r = c.check_text("# nothing here\n")
        check(r["ok"] is False and codes(r) == ["MALFORMED"] and r["total_entries"] == 0,
              "file with no entries is MALFORMED")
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
