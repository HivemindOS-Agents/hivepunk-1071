#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir fixtures only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as c

CHECKS = 0
PASSED = 0
DISCLOSURE = "Unofficial check: test fixture disclosure, not affiliated."
GOOD = ("package=@oakagentkit/addon\n"
        "repo=https://github.com/OakAgentKit/oak\n"
        "commit=edd889b3fdd0a0964533086d21d3e66d6801219b\n"
        "version=0.0.0-test\n"
        "disclosure=" + DISCLOSURE + "\n")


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
        good = td / "good.txt"
        good.write_text(GOOD, encoding="utf-8")
        # Parse and MATCH.
        data = c.parse_saved_read(GOOD)
        check(data["commit"] == c.PINNED_COMMIT, "parse: pinned commit read")
        check(data["disclosure"] == DISCLOSURE, "parse: disclosure kept verbatim")
        r = c.check_text(GOOD, expected_disclosure=DISCLOSURE)
        check(r["verdict"] == "MATCH", "good read: MATCH")
        check(r["disclosure"] == DISCLOSURE, "good read: disclosure echoed exactly")
        check(all(x["ok"] for x in r["checks"]), "good read: all sub-checks ok")
        r = c.check_file(str(good))
        check(r["verdict"] == "MATCH", "check_file: MATCH without expected disclosure")
        # Mismatches: commit, package, repo, version, disclosure.
        for label, old, new in (("commit", c.PINNED_COMMIT, "0" * 40),
                                ("package", "@oakagentkit/addon", "@oakagentkit/other"),
                                ("repo", "https://github.com/OakAgentKit/oak", "https://example.invalid/oak"),
                                ("version", "0.0.0-test", ""),
                                ("disclosure", DISCLOSURE, "different text")):
            r = c.check_text(GOOD.replace(old, new), expected_disclosure=DISCLOSURE if label == "disclosure" else None)
            check(r["verdict"] == "MISMATCH", "mismatch detected: %s" % label)
        # Exact disclosure: paraphrase must fail when expected is given.
        r = c.check_text(GOOD, expected_disclosure=DISCLOSURE + " ")
        check(r["verdict"] == "MISMATCH", "exact disclosure: trailing change fails")
        check(r["disclosure"] == DISCLOSURE, "exact disclosure: saved text still echoed verbatim")
        # Missing key, bad line, duplicate key, unreadable file.
        r = c.check_text(GOOD.replace("version=0.0.0-test\n", ""))
        check(r["verdict"] == "MISMATCH", "missing version: MISMATCH")
        r = c.check_text("not-a-key-value-line\n")
        check(r["verdict"] == "MISMATCH" and not r["checks"][0]["ok"], "bad line: MISMATCH not crash")
        r = c.check_text(GOOD + "version=1.0.0\n")
        check(r["verdict"] == "MISMATCH", "duplicate key: MISMATCH")
        r = c.check_file(str(td / "no-such-file.txt"))
        check(r["verdict"] == "MISMATCH", "unreadable file: MISMATCH not crash")
        # Comments and blank lines are ignored.
        r = c.check_text("# saved read\n\n" + GOOD)
        check(r["verdict"] == "MATCH", "comments/blank lines ignored")
        # format_result includes disclosure verbatim.
        out = c.format_result(c.check_text(GOOD))
        check("disclosure: " + DISCLOSURE in out, "format: exact disclosure in output")
        check("verdict: MATCH" in out, "format: verdict in output")
        # CLI: match, mismatch, json, usage.
        rc, out = cli([str(good)])
        check(rc == 0 and "verdict: MATCH" in out and DISCLOSURE in out, "CLI match exits 0 with disclosure")
        bad = td / "bad.txt"
        bad.write_text(GOOD.replace(c.PINNED_COMMIT, "0" * 40), encoding="utf-8")
        rc, out = cli([str(bad)])
        check(rc == 1 and "verdict: MISMATCH" in out, "CLI mismatch exits 1")
        rc, out = cli(["--json", "--expect-disclosure", DISCLOSURE, str(good)])
        check(rc == 0 and json.loads(out)["disclosure"] == DISCLOSURE, "CLI --json parses, disclosure exact")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus"])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
