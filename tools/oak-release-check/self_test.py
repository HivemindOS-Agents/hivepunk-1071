#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only.

Checks the checker against the in-folder standalone fixture
saved_read_example.json (repo/commit/url/package/disclosure,
pinned commit edd889b3fdd0a0964533086d21d3e66d6801219b), plus
wrong-commit and CLI --json cases. The disclosure text is an
example placeholder, not a claim about the real disclosure.
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as c

CHECKS = PASSED = 0
PIN = c.PINNED_COMMIT
EXAMPLE_DISCLOSURE = "EXAMPLE ONLY: unofficial checker example disclosure text."
FIXTURE_PATH = HERE / "saved_read_example.json"
SAVED_READ_EXAMPLE = {
    "repo": "OakAgentKit/oak",
    "commit": PIN,
    "url": "https://github.com/OakAgentKit/oak@" + PIN,
    "package": "@oakagentkit/addon",
    "disclosure": EXAMPLE_DISCLOSURE,
}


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


def codes(findings):
    return [f["code"] for f in findings]


def main():
    check(PIN == "edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned commit is edd889b3fdd0a0964533086d21d3e66d6801219b")
    check(FIXTURE_PATH.is_file(), "in-folder saved_read_example.json exists")
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    check(fixture == SAVED_READ_EXAMPLE, "in-folder fixture matches SAVED_READ_EXAMPLE exactly")
    check(sorted(fixture) == ["commit", "disclosure", "package", "repo", "url"], "in-folder fixture has only repo/commit/url/package/disclosure")
    check(c.check_saved_read(fixture) == [], "in-folder fixture is clean via library")
    check(c.check_saved_read(fixture, expected_disclosure=EXAMPLE_DISCLOSURE) == [], "in-folder fixture matches its exact example disclosure")
    check(c.check_file(str(FIXTURE_PATH)) == [], "in-folder fixture is clean via check_file")
    bad = dict(fixture, commit="0" * 40)
    check(codes(c.check_saved_read(bad)) == ["wrong_commit"], "wrong commit derived from in-folder fixture is flagged")
    rc, out = cli([str(FIXTURE_PATH), "--json"])
    check(rc == 0 and json.loads(out)["ok"] is True, "CLI --json on in-folder fixture exits 0 and reports ok")
    rc, out = cli([str(FIXTURE_PATH)])
    check(rc == 0 and ": ok" in out, "CLI text on in-folder fixture exits 0")
    check(c.check_saved_read(SAVED_READ_EXAMPLE) == [], "saved-read example fixture is clean")
    check(c.check_saved_read(SAVED_READ_EXAMPLE, expected_disclosure=EXAMPLE_DISCLOSURE) == [], "example fixture matches its exact example disclosure")
    bad = dict(SAVED_READ_EXAMPLE, commit="0" * 40)
    check(codes(c.check_saved_read(bad)) == ["wrong_commit"], "wrong commit is flagged")
    bad = dict(SAVED_READ_EXAMPLE, disclosure=EXAMPLE_DISCLOSURE + " ")
    check(codes(c.check_saved_read(bad, expected_disclosure=EXAMPLE_DISCLOSURE)) == ["disclosure_mismatch"], "disclosure differing by one space is a mismatch")
    bad = dict(SAVED_READ_EXAMPLE, repo="other/oak")
    check("wrong_repo" in codes(c.check_saved_read(bad)), "wrong repo is flagged")
    bad = dict(SAVED_READ_EXAMPLE, package="@oakagentkit/other")
    check("wrong_package" in codes(c.check_saved_read(bad)), "wrong package is flagged")
    bad = {k: v for k, v in SAVED_READ_EXAMPLE.items() if k != "disclosure"}
    check(codes(c.check_saved_read(bad)) == ["missing_field"], "missing disclosure field is flagged")
    check(codes(c.check_saved_read([1, 2])) == ["not_an_object"], "non-object saved read is flagged")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        saved = td / "saved_read_example.json"
        saved.write_text(json.dumps(SAVED_READ_EXAMPLE, indent=2), encoding="utf-8")
        disc = td / "disclosure.txt"
        disc.write_text(EXAMPLE_DISCLOSURE + "\n", encoding="utf-8")
        rc, out = cli([str(saved), "--expected-disclosure", str(disc)])
        check(rc == 0 and ": ok" in out, "CLI exits 0 on the example fixture with exact disclosure")
        rc, out = cli([str(saved), "--json"])
        check(rc == 0 and json.loads(out)["ok"] is True, "CLI --json exits 0 and reports ok")
        wrong = td / "wrong.json"
        wrong.write_text(json.dumps(dict(SAVED_READ_EXAMPLE, commit="1" * 40)), encoding="utf-8")
        rc, out = cli([str(wrong)])
        check(rc == 1 and "wrong_commit" in out, "CLI exits 1 on wrong commit")
        rc, out = cli([str(wrong), "--json"])
        check(rc == 1 and json.loads(out)["ok"] is False, "CLI --json exits 1 on wrong commit")
        broken = td / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        rc, out = cli([str(broken)])
        check(rc == 1 and "parse_error" in out, "CLI exits 1 on parse error")
        rc, out = cli([str(td / "missing.json")])
        check(rc == 1 and "unreadable" in out, "CLI exits 1 on unreadable file")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 with no arguments")
        rc, out = cli([str(saved), "--json", "--json"])
        check(rc == 2, "CLI exits 2 on duplicated --json")
        rc, out = cli([str(saved), "--bogus"])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
