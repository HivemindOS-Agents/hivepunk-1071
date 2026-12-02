#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp files only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as o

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


MATCH_JSON = json.dumps({
    "name": "@oakagentkit/addon",
    "version": "0.1.0",
    "repository": "https://github.com/OakAgentKit/oak",
    "gitHead": o.PINNED_COMMIT,
}, indent=2)

MATCH_KV = """# saved read (fixture)
package: @oakagentkit/addon
version: 0.1.0
repo: OakAgentKit/oak
commit: %s
""" % o.PINNED_COMMIT

MISMATCH_COMMIT = json.dumps({
    "name": "@oakagentkit/addon",
    "repository": "https://github.com/OakAgentKit/oak",
    "gitHead": "0000000000000000000000000000000000000000",
})

MISMATCH_REPO = "package: @oakagentkit/addon\nrepo: example/other\ncommit: %s\n" % o.PINNED_COMMIT

MISMATCH_PACKAGE = "package: @oakagentkit/other\nrepo: OakAgentKit/oak\ncommit: %s\n" % o.PINNED_COMMIT

MISSING_COMMIT = "package: @oakagentkit/addon\nrepo: OakAgentKit/oak\nversion: 0.1.0\n"


def main():
    check(o.PINNED_COMMIT == "edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned commit constant is the opp-1071-319 pin")
    check(o.PINNED_REPO == "https://github.com/OakAgentKit/oak", "pinned repo constant")
    check(o.PINNED_PACKAGE == "@oakagentkit/addon", "pinned package constant")
    check("unofficial" in o.DISCLOSURE.lower() and "OakAgentKit" in o.DISCLOSURE, "disclosure names unofficial status and OakAgentKit")
    check(o.normalise_repo("https://github.com/OakAgentKit/oak.git") == "oakagentkit/oak", "repo normalisation drops scheme/.git and lowercases")
    check(o.normalise_repo("OakAgentKit/oak/") == "oakagentkit/oak", "repo normalisation drops trailing slash")
    f = o.parse_saved_text(MATCH_JSON)
    check(f.get("package") == "@oakagentkit/addon" and f.get("commit") == o.PINNED_COMMIT, "JSON saved read parsed (name/gitHead aliases)")
    check(f.get("repo") == "https://github.com/OakAgentKit/oak", "JSON repository parsed")
    f2 = o.parse_saved_text(MATCH_KV)
    check(f2.get("commit") == o.PINNED_COMMIT and f2.get("version") == "0.1.0", "key/value saved read parsed")
    check(o.parse_saved_text("") == {}, "empty text -> no fields")
    check(o.parse_saved_text("hello world\nno pins here\n") == {}, "prose -> no fields, no crash")
    check(o.parse_saved_text(o.PINNED_COMMIT).get("commit") == o.PINNED_COMMIT, "bare commit line parsed")
    r = o.check_fields(f)
    check(r["verdict"] == o.MATCH, "full matching JSON -> MATCH")
    check(all(c["status"] == "ok" for c in r["checks"]), "all checks ok on MATCH")
    check(o.check_fields(f2)["verdict"] == o.MATCH, "full matching key/value -> MATCH")
    check(o.check_fields(o.parse_saved_text(MISMATCH_COMMIT))["verdict"] == o.MISMATCH, "different commit -> MISMATCH")
    check(o.check_fields(o.parse_saved_text(MISMATCH_REPO))["verdict"] == o.MISMATCH, "different repo -> MISMATCH")
    check(o.check_fields(o.parse_saved_text(MISMATCH_PACKAGE))["verdict"] == o.MISMATCH, "different package -> MISMATCH")
    check(o.check_fields(o.parse_saved_text(MISSING_COMMIT))["verdict"] == o.UNKNOWN, "missing commit -> UNKNOWN, never guessed")
    check(o.check_fields({})["verdict"] == o.UNKNOWN, "no fields -> UNKNOWN")
    both = o.parse_saved_text(MISMATCH_COMMIT + "\n" + MISSING_COMMIT)
    check(o.check_fields(both)["verdict"] == o.MISMATCH, "present contradiction beats missing field")
    check(o.DISCLOSURE in o.format_report(r), "text report includes exact disclosure")
    check("verdict: MATCH" in o.format_report(r), "text report shows verdict")
    check("UNTESTED" in o.format_report(r), "text report marks live data UNTESTED")
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.json"
        good.write_text(MATCH_JSON)
        bad = Path(td) / "bad.json"
        bad.write_text(MISMATCH_COMMIT)
        unk = Path(td) / "unk.txt"
        unk.write_text(MISSING_COMMIT)
        missing = Path(td) / "nope.json"
        check(o.main([str(good)]) == 0, "CLI exits 0 on MATCH")
        check(o.main([str(bad)]) == 1, "CLI exits 1 on MISMATCH")
        check(o.main([str(unk)]) == 2, "CLI exits 2 on UNKNOWN")
        check(o.main([str(missing)]) == 2, "CLI exits 2 on unreadable file")
        check(o.check_file(missing)["verdict"] == o.UNKNOWN, "unreadable file -> UNKNOWN report, no crash")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = o.main(["--json", str(good)])
        parsed = json.loads(buf.getvalue())
        check(rc == 0 and parsed["verdict"] == o.MATCH and parsed["disclosure"] == o.DISCLOSURE, "--json parses with verdict and disclosure")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = o.main(["--expected-commit", "f" * 40, str(good)])
        check(rc == 1, "CLI --expected-commit override can yield MISMATCH")
    check(o.main([]) == 2, "CLI exits 2 without saved file")
    # Extended checks: run the checker on the shipped example file.
    saved = HERE / "examples" / "saved_read.txt"
    check(saved.is_file(), "examples/saved_read.txt present in tool folder")
    saved_report = o.check_file(str(saved))
    check(saved_report["verdict"] == o.MATCH, "examples/saved_read.txt -> MATCH")
    check(all(c["status"] == "ok" for c in saved_report["checks"]), "examples/saved_read.txt all sub-checks ok")
    buf = io.StringIO()
    with redirect_stdout(buf):
        saved_rc = o.main([str(saved)])
    saved_out = buf.getvalue()
    check(saved_rc == 0, "CLI on examples/saved_read.txt exits 0")
    check("verdict: MATCH" in saved_out, "CLI on examples/saved_read.txt prints verdict: MATCH")
    check(o.DISCLOSURE in saved_out and "saved version: 0.0.0-example" in saved_out, "CLI on examples/saved_read.txt prints disclosure and saved version")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
