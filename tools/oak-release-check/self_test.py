#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as c

CHECKS = PASSED = 0
EXPECTED_DISCLOSURE = "Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak."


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


def details(r, code):
    return [f["detail"] for f in r["findings"] if f["code"] == code]


OK = (
    "# OAK RELEASES\n\n"
    "- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py | 12/12 passed\n"
    "- oak-2 | https://example.com/oak-2 | oak-2 | python3 self_test.py | 9/9 passed\n"
    "- oak-3 | https://example.com/oak-3 | oak-3 | python3 self_test.py | 7/7 passed\n"
)

BAD = (
    "# OAK RELEASES\n\n"
    "- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py\n"
    "- broken-entry\n"
)

DUP_LINE = "- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py | 12/12 passed\n"


def write_file(folder, text, name):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    check(readme.splitlines()[:1] == [EXPECTED_DISCLOSURE],
          "disclosure: the top of the README has the exact disclosure for Oak")
    with tempfile.TemporaryDirectory() as td:
        ok_path = write_file(td, OK, "ok.md")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["total_entries"] == 3,
              "ok file passes with 3 entries")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"] == {"total_entries": 3,
                               "by_code": {"MALFORMED": 0, "MISSING_ENTRIES": 0, "MISSING_NAME": 0,
                                           "MISSING_URL": 0, "MISSING_OAK_ID": 0,
                                           "MISSING_VERIFICATION": 0, "MISSING_SELFTEST": 0,
                                           "DUPLICATE_ENTRY": 0, "DUPLICATE_OAK_ID": 0,
                                           "DUPLICATE_NAME": 0}},
              "summary on ok file is total_entries 3, zero codes")
        parsed = c.parse_releases(OK)
        check(len(parsed["entries"]) == 3 and parsed["entries"][0]["parts"][2] == "oak-1",
              "parse reads oak id field")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_entries: 3" in txt and "MISSING_URL: 0" in txt
              and "MISSING_OAK_ID: 0" in txt and "DUPLICATE_ENTRY: 0" in txt
              and "DUPLICATE_OAK_ID: 0" in txt and "DUPLICATE_NAME: 0" in txt and "ok: true" in txt,
              "CLI --summary on ok file prints totals and zero counts")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_entries: 3" in txt, "CLI --summary after path works")
        bad_path = write_file(td, BAD, "bad.md")
        r = c.check_file(bad_path)
        check(r["ok"] is False and "MISSING_SELFTEST" in codes(r)
              and "MISSING_URL" in codes(r) and "MISSING_OAK_ID" in codes(r)
              and "MISSING_VERIFICATION" in codes(r),
              "bad file is MISSING_SELFTEST, MISSING_URL, MISSING_OAK_ID and MISSING_VERIFICATION")
        check(r["summary"]["total_entries"] == 2
              and r["summary"]["by_code"]["MISSING_SELFTEST"] == 2
              and r["summary"]["by_code"]["MISSING_OAK_ID"] == 2,
              "summary on bad file counts by finding code and total entries")
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_entries: 2" in txt and "MISSING_SELFTEST: 2" in txt
              and "MISSING_OAK_ID: 2" in txt and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad file prints counts, exit 1, no traceback")
        rc, txt = cli(["--summary", str(Path(td) / "missing.md")])
        check(rc == 1 and "total_entries: 0" in txt and "MISSING_FILE" in txt
              and "Traceback" not in txt,
              "CLI --summary missing file exit 1, total 0, no traceback")
        r = c.check_text("# OAK RELEASES\n\nno entries here\n")
        check(r["ok"] is False and codes(r) == ["MISSING_ENTRIES"],
              "no entries is MISSING_ENTRIES only")
        r = c.check_text("- x | not-a-url | oak-x | python3 self_test.py | passed\n")
        check("MISSING_URL" in codes(r), "non-http URL is MISSING_URL")
        r = c.check_text("-  | https://example.com/x | oak-x | python3 self_test.py | passed\n")
        check("MISSING_NAME" in codes(r), "empty name is MISSING_NAME")
        for bad_id in ("oak1", "oak-", "oak-Oak", "oak--x", "oak-x_y"):
            r = c.check_text("- x | https://example.com/x | " + bad_id + " | python3 self_test.py | passed\n")
            check("MISSING_OAK_ID" in codes(r), "bad oak id %r is MISSING_OAK_ID" % bad_id)
        r = c.check_text("- x | https://example.com/x | oak-good-1 | python3 self_test.py | passed\n")
        check(r["ok"] is True, "valid oak id passes")
        dup_exact = DUP_LINE + DUP_LINE
        r = c.check_text(dup_exact)
        check(r["ok"] is False and codes(r).count("DUPLICATE_ENTRY") == 1
              and r["summary"]["by_code"]["DUPLICATE_ENTRY"] == 1,
              "exact duplicate entries are one DUPLICATE_ENTRY")
        check(codes(r).count("DUPLICATE_OAK_ID") == 0
              and r["summary"]["by_code"]["DUPLICATE_OAK_ID"] == 0
              and codes(r).count("DUPLICATE_NAME") == 0
              and r["summary"]["by_code"]["DUPLICATE_NAME"] == 0,
              "same entry duplicated does not double-count as DUPLICATE_OAK_ID or DUPLICATE_NAME")
        dup_norm = (DUP_LINE +
                    "-  OAK-1   |   https://EXAMPLE.com/oak-1  |  oak-1 | python3 self_test.py | 12/12 passed.\n")
        r = c.check_text(dup_norm)
        check(codes(r).count("DUPLICATE_ENTRY") == 1,
              "case/whitespace/punctuation duplicates are DUPLICATE_ENTRY")
        distinct = DUP_LINE + "- other | https://example.com/oak-other | oak-other | python3 self_test.py | 1/1 passed\n"
        r = c.check_text(distinct)
        check(r["ok"] is True and "DUPLICATE_ENTRY" not in codes(r),
              "distinct entries are not DUPLICATE_ENTRY")
        r = c.check_text(DUP_LINE * 3)
        check(codes(r).count("DUPLICATE_ENTRY") == 1 and r["summary"]["total_entries"] == 3,
              "three copies are one DUPLICATE_ENTRY finding")
        other = "- other | https://example.com/oak-other | oak-other | python3 self_test.py | 1/1 passed\n"
        r = c.check_text(DUP_LINE + other + DUP_LINE + other)
        check(codes(r).count("DUPLICATE_ENTRY") == 2,
              "two duplicated entries are two DUPLICATE_ENTRY findings")
        same_name_diff = (DUP_LINE +
                          "- oak-1 | https://example.com/other | oak-other | python3 self_test.py | 12/12 passed\n")
        r = c.check_text(same_name_diff)
        check("DUPLICATE_ENTRY" not in codes(r),
              "same name with different URL/oak id is not a duplicate entry")
        dup_path = write_file(td, dup_exact, "dup.md")
        rc, txt = cli(["--summary", str(dup_path)])
        check(rc == 1 and "DUPLICATE_ENTRY: 1" in txt and "Traceback" not in txt,
              "CLI --summary counts DUPLICATE_ENTRY, exit 1")
        share_exact = (DUP_LINE +
                       "- other | https://example.com/oak-other | oak-1 | python3 self_test.py | 1/1 passed\n")
        r = c.check_text(share_exact)
        check(codes(r).count("DUPLICATE_OAK_ID") == 1
              and r["summary"]["by_code"]["DUPLICATE_OAK_ID"] == 1
              and "oak-1" in details(r, "DUPLICATE_OAK_ID")[0]
              and "2 times" in details(r, "DUPLICATE_OAK_ID")[0]
              and "DUPLICATE_ENTRY" not in codes(r),
              "exact duplicate oak ids across distinct entries are one DUPLICATE_OAK_ID naming id and count")
        share_case = ("- a | https://example.com/a | OAK-1 | python3 self_test.py | passed\n"
                      "- b | https://example.com/b |  oak-1  | python3 self_test.py | passed\n")
        r = c.check_text(share_case)
        check(codes(r).count("DUPLICATE_OAK_ID") == 1
              and "oak-1" in details(r, "DUPLICATE_OAK_ID")[0],
              "case/whitespace duplicate oak ids are one DUPLICATE_OAK_ID")
        distinct_ids = ("- a | https://example.com/a | oak-a | python3 self_test.py | passed\n"
                        "- b | https://example.com/b | oak-b | python3 self_test.py | passed\n")
        r = c.check_text(distinct_ids)
        check(r["ok"] is True and "DUPLICATE_OAK_ID" not in codes(r),
              "distinct oak ids are not flagged as DUPLICATE_OAK_ID")
        share_three = ("- a | https://example.com/a | oak-1 | python3 self_test.py | passed\n"
                       "- b | https://example.com/b | oak-1 | python3 self_test.py | passed\n"
                       "- c | https://example.com/c | oak-1 | python3 self_test.py | passed\n")
        r = c.check_text(share_three)
        check(codes(r).count("DUPLICATE_OAK_ID") == 1
              and r["summary"]["by_code"]["DUPLICATE_OAK_ID"] == 1
              and "3 times" in details(r, "DUPLICATE_OAK_ID")[0],
              "three entries sharing one oak id are one DUPLICATE_OAK_ID finding")
        share_path = write_file(td, share_exact, "share.md")
        rc, txt = cli(["--summary", str(share_path)])
        check(rc == 1 and "DUPLICATE_OAK_ID: 1" in txt and "Traceback" not in txt,
              "CLI --summary counts DUPLICATE_OAK_ID, exit 1")
        name_exact = (DUP_LINE +
                      "- oak-1 | https://example.com/oak-other | oak-other | python3 self_test.py | 1/1 passed\n")
        r = c.check_text(name_exact)
        check(codes(r).count("DUPLICATE_NAME") == 1
              and r["summary"]["by_code"]["DUPLICATE_NAME"] == 1
              and "oak-1" in details(r, "DUPLICATE_NAME")[0]
              and "2 times" in details(r, "DUPLICATE_NAME")[0]
              and "DUPLICATE_ENTRY" not in codes(r),
              "exact duplicate names across distinct entries are one DUPLICATE_NAME naming name and count")
        name_case = ("- My Tool | https://example.com/a | oak-a | python3 self_test.py | passed\n"
                     "-  my   tool. | https://example.com/b | oak-b | python3 self_test.py | passed\n")
        r = c.check_text(name_case)
        check(codes(r).count("DUPLICATE_NAME") == 1
              and "my tool" in details(r, "DUPLICATE_NAME")[0],
              "case/whitespace/punctuation duplicate names are one DUPLICATE_NAME")
        distinct_names = ("- a | https://example.com/a | oak-a | python3 self_test.py | passed\n"
                          "- b | https://example.com/b | oak-b | python3 self_test.py | passed\n")
        r = c.check_text(distinct_names)
        check(r["ok"] is True and "DUPLICATE_NAME" not in codes(r),
              "distinct names are not flagged as DUPLICATE_NAME")
        name_three = ("- tool | https://example.com/a | oak-a | python3 self_test.py | passed\n"
                      "- tool | https://example.com/b | oak-b | python3 self_test.py | passed\n"
                      "- tool | https://example.com/c | oak-c | python3 self_test.py | passed\n")
        r = c.check_text(name_three)
        check(codes(r).count("DUPLICATE_NAME") == 1
              and r["summary"]["by_code"]["DUPLICATE_NAME"] == 1
              and "3 times" in details(r, "DUPLICATE_NAME")[0],
              "three entries sharing one name are one DUPLICATE_NAME finding")
        name_trunc = ("- tool | https://example.com/a\n"
                      "- tool | https://example.com/b | oak-b | python3 self_test.py | passed\n")
        r = c.check_text(name_trunc)
        check("DUPLICATE_NAME" not in codes(r),
              "truncated entry name is not counted for DUPLICATE_NAME")
        name_path = write_file(td, name_exact, "name.md")
        rc, txt = cli(["--summary", str(name_path)])
        check(rc == 1 and "DUPLICATE_NAME: 1" in txt and "Traceback" not in txt,
              "CLI --summary counts DUPLICATE_NAME, exit 1")
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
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
