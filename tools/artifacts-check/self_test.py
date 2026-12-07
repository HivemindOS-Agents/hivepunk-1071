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
    "- goal-check | https://example.com/goal-check | python3 self_test.py | 29/29 passed\n"
    "- artifacts-check | https://example.com/artifacts-check | python3 self_test.py | 21/21 passed\n"
    "- receipt-check | https://example.com/receipt-check | python3 self_test.py | 21/21 passed\n"
)

BAD = (
    "# ARTIFACTS\n\n"
    "- goal-check | https://example.com/goal-check | python3 self_test.py\n"
    "- broken-entry\n"
)


def write_file(folder, text, name):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok ---
        ok_path = write_file(td, OK, "ok.md")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["total_entries"] == 3,
              "ok file passes with 3 entries")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"] == {"total_entries": 3,
                               "by_code": {"MALFORMED": 0, "MISSING_ENTRIES": 0, "MISSING_NAME": 0,
                                           "MISSING_URL": 0, "MISSING_VERIFICATION": 0,
                                           "MISSING_SELFTEST": 0, "DUPLICATE_ENTRY": 0}},
              "summary on ok file is total_entries 3, zero codes")
        parsed = c.parse_artifacts(OK)
        check(len(parsed["entries"]) == 3 and parsed["entries"][0]["parts"][0] == "goal-check",
              "parse reads entry name field")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_entries: 3" in txt and "MISSING_URL: 0" in txt
              and "DUPLICATE_ENTRY: 0" in txt and "ok: true" in txt,
              "CLI --summary on ok file prints totals and zero counts")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_entries: 3" in txt, "CLI --summary after path works")
        # --- bad file ---
        bad_path = write_file(td, BAD, "bad.md")
        r = c.check_file(bad_path)
        check(r["ok"] is False and "MISSING_SELFTEST" in codes(r)
              and "MISSING_URL" in codes(r) and "MISSING_VERIFICATION" in codes(r),
              "bad file is MISSING_SELFTEST, MISSING_URL and MISSING_VERIFICATION")
        check(r["summary"]["total_entries"] == 2
              and r["summary"]["by_code"]["MISSING_SELFTEST"] == 2
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 0,
              "summary on bad file counts by finding code and total entries")
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_entries: 2" in txt and "MISSING_SELFTEST: 2" in txt
              and "DUPLICATE_ENTRY: 0" in txt and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad file prints counts, exit 1, no traceback")
        rc, txt = cli(["--summary", str(Path(td) / "missing.md")])
        check(rc == 1 and "total_entries: 0" in txt and "MISSING_FILE" in txt
              and "Traceback" not in txt,
              "CLI --summary missing file exit 1, total 0, no traceback")
        # --- specific codes ---
        r = c.check_text("# ARTIFACTS\n\nno entries here\n")
        check(r["ok"] is False and codes(r) == ["MISSING_ENTRIES"],
              "no entries is MISSING_ENTRIES only")
        r = c.check_text("- x | not-a-url | python3 self_test.py | passed\n")
        check("MISSING_URL" in codes(r), "non-http URL is MISSING_URL")
        r = c.check_text("-  | https://example.com/x | python3 self_test.py | passed\n")
        check("MISSING_NAME" in codes(r), "empty name is MISSING_NAME")
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        # --- duplicate entries ---
        check(c.normalise_entry("  Goal-Check  |  HTTPS://EXAMPLE.COM/X. ") == "goal-check | https://example.com/x",
              "normalise_entry lowercases, collapses space, strips punctuation")
        check(c.normalise_entry("a | https://example.com") != c.normalise_entry("b | https://example.com"),
              "normalise_entry keeps distinct entries distinct")
        dup = OK + "- goal-check | https://example.com/goal-check | python3 self_test.py | 29/29 passed\n"
        r = c.check_text(dup)
        check(r["ok"] is False and codes(r) == ["DUPLICATE_ENTRY"]
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 1
              and "goal-check" in r["findings"][0]["detail"],
              "exact duplicate entry is DUPLICATE_ENTRY once")
        dup2 = OK + "-  GOAL-CHECK   |   https://example.com/goal-check  |  python3   self_test.py  |  29/29 passed.\n"
        r = c.check_text(dup2)
        check(codes(r) == ["DUPLICATE_ENTRY"]
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 1,
              "case/whitespace/punctuation duplicate entry is DUPLICATE_ENTRY")
        dup_path = write_file(td, dup, "dup.md")
        rc, txt = cli(["--summary", str(dup_path)])
        check(rc == 1 and "DUPLICATE_ENTRY: 1" in txt and "total_entries: 4" in txt
              and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on duplicate file prints DUPLICATE_ENTRY: 1, exit 1")
        triple = dup + "- goal-check | https://example.com/goal-check | python3 self_test.py | 29/29 passed\n"
        r = c.check_text(triple)
        check(codes(r) == ["DUPLICATE_ENTRY"]
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 1,
              "three copies of one entry is one DUPLICATE_ENTRY finding")
        two_pairs = ("- a | https://example.com/a | v1 | passed\n"
                     "- b | https://example.com/b | v2 | passed\n"
                     "- A | https://example.com/a | v1 | passed\n"
                     "- B | https://example.com/b | v2 | passed\n")
        r = c.check_text(two_pairs)
        check(codes(r) == ["DUPLICATE_ENTRY", "DUPLICATE_ENTRY"]
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 2,
              "two duplicated entries give two DUPLICATE_ENTRY findings")
        check("DUPLICATE_ENTRY" not in codes(c.check_text(OK)),
              "distinct entries are not DUPLICATE_ENTRY")
        r = c.check_text("- a | https://example.com/a | v1 | passed\n- a | https://example.com/other | v1 | passed\n")
        check("DUPLICATE_ENTRY" not in codes(r),
              "same name with different URL is not a duplicate entry")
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
