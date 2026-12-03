#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp files only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as c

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


def run_cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def main():
    check(c.PINNED_COMMIT == "edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned commit is edd889b3fdd0a0964533086d21d3e66d6801219b")
    check(c.PINNED_REPO == "https://github.com/OakAgentKit/oak", "pinned repo")
    check(c.EXPECTED_PACKAGE == "@oakagentkit/addon", "expected package")
    check("Unofficial" in c.DISCLOSURE and c.PINNED_COMMIT in c.DISCLOSURE, "disclosure states unofficial and pinned commit")
    check("not a live" in c.DISCLOSURE, "disclosure states not a live fetch")
    check(c.parse_saved_read("package=@oakagentkit/addon\ncommit=abc\n") == {"package": "@oakagentkit/addon", "commit": "abc"}, "key=value parsed")
    check(c.parse_saved_read("# comment\n\nnoequals\n") == {}, "comments/blanks/no-equals ignored")
    check(c.check_saved({"package": "@oakagentkit/addon", "repo": c.PINNED_REPO, "commit": c.PINNED_COMMIT, "version": "0.0.0-example"})[0] == "MATCH", "all pinned fields -> MATCH")
    check(c.check_saved({"package": "@oakagentkit/addon", "repo": c.PINNED_REPO, "commit": "deadbeef", "version": "1"})[0] == "MISMATCH", "wrong commit -> MISMATCH")
    check(c.check_saved({"package": "other", "repo": c.PINNED_REPO, "commit": c.PINNED_COMMIT, "version": "1"})[0] == "MISMATCH", "wrong package -> MISMATCH")
    check(c.check_saved({"package": "@oakagentkit/addon", "repo": "https://example.invalid/x", "commit": c.PINNED_COMMIT, "version": "1"})[0] == "MISMATCH", "wrong repo -> MISMATCH")
    check(c.check_saved({"package": "@oakagentkit/addon", "repo": c.PINNED_REPO, "commit": c.PINNED_COMMIT})[0] == "MISMATCH", "missing version -> MISMATCH")
    check(c.check_saved({})[0] == "UNKNOWN", "empty -> UNKNOWN")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = td / "good.txt"
        good.write_text("package=@oakagentkit/addon\nrepo=https://github.com/OakAgentKit/oak\ncommit=%s\nversion=0.0.0-example\n" % c.PINNED_COMMIT)
        bad = td / "bad.txt"
        bad.write_text("package=@oakagentkit/addon\nrepo=https://github.com/OakAgentKit/oak\ncommit=000\nversion=1\n")
        missing = td / "nope.json"
        check(c.check_file(str(good))["verdict"] == "MATCH", "good file -> MATCH")
        check(c.check_file(str(bad))["verdict"] == "MISMATCH", "bad file -> MISMATCH")
        rep = c.check_file(str(missing))
        check(rep["verdict"] == "UNKNOWN" and rep["error"], "unreadable file -> UNKNOWN with error, no crash")
        rc, out = run_cli([str(good)])
        check(rc == 0 and "verdict: MATCH" in out, "CLI on good file exits 0 and prints verdict MATCH")
        check("disclosure:" in out and "saved version: 0.0.0-example" in out, "CLI prints disclosure and saved version")
        rc, out = run_cli([str(bad)])
        check(rc == 1 and "verdict: MISMATCH" in out, "CLI on bad file exits 1")
        rc, out = run_cli([str(missing)])
        check(rc == 2, "CLI on unreadable file exits 2")
        rc, out = run_cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without file")
    example = HERE / "examples" / "saved_read.txt"
    check(example.is_file(), "examples/saved_read.txt present in tool folder")
    if example.is_file():
        rep = c.check_file(str(example))
        check(rep["verdict"] == "MATCH", "examples/saved_read.txt -> MATCH")
        check(all(not r for r in [rep["reasons"]]) or rep["reasons"] == [], "examples/saved_read.txt all sub-checks ok")
        rc, out = run_cli([str(example)])
        check(rc == 0, "CLI on examples/saved_read.txt exits 0")
        check("verdict: MATCH" in out, "CLI on examples/saved_read.txt prints verdict: MATCH")
        check("disclosure:" in out and "saved version:" in out, "CLI on examples/saved_read.txt prints disclosure and saved version")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
