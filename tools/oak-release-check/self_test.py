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
import oak_release_check as o

CHECKS = 0
PASSED = 0
PIN = o.PINNED_COMMIT
DISCLOSURE = "Unofficial fixture disclosure for offline tests only.\nLine two: not affiliated."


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
        rc = o.main(args)
    return rc, buf.getvalue()


def statuses(result):
    return [f["status"] for f in result["findings"]]


def write_saved(td, name, data):
    p = td / name
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def good():
    return {"repository": "OakAgentKit/oak", "commit": PIN, "package": "@oakagentkit/addon", "disclosure": DISCLOSURE, "declarations": [{"name": "installAddon", "kind": "function"}, {"name": "AddonOptions", "kind": "interface"}]}


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        expected = td / "expected.txt"
        expected.write_text(DISCLOSURE + "\n", encoding="utf-8")
        exp = str(expected)
        saved = write_saved(td, "good.json", good())
        r = o.check_saved_read(saved, exp)
        check(r["ok"] and r["findings"] == [] and r["declaration_count"] == 2, "matching saved read is ok with 2 declarations")
        check(r["declarations"] == ["installAddon", "AddonOptions"], "declaration names recorded in order")
        rc, out = cli([saved, "--expected-disclosure", exp])
        check(rc == 0 and ": ok," in out, "CLI exits 0 on a matching saved read")
        rc, out = cli([saved, "--expected-disclosure", exp, "--json"])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["pinned_commit"] == PIN, "CLI --json exits 0 and reports the pinned commit")
        bad_commit = good(); bad_commit["commit"] = "0" * 40
        r = o.check_saved_read(write_saved(td, "bad_commit.json", bad_commit), exp)
        check(statuses(r) == ["commit_mismatch"] and not r["ok"], "wrong commit is a commit_mismatch finding")
        check(PIN in r["findings"][0]["detail"], "commit_mismatch detail names the pinned commit")
        rc, out = cli([write_saved(td, "bad_commit2.json", bad_commit), "--expected-disclosure", exp])
        check(rc == 1 and "commit_mismatch" in out, "CLI exits 1 on a commit mismatch")
        upper = good(); upper["commit"] = PIN.upper()
        r = o.check_saved_read(write_saved(td, "upper.json", upper), exp)
        check(r["ok"], "upper-case commit hash is accepted as the same pin")
        bad_disc = good(); bad_disc["disclosure"] = DISCLOSURE + " "
        r = o.check_saved_read(write_saved(td, "bad_disc.json", bad_disc), exp)
        check(statuses(r) == ["disclosure_mismatch"], "one extra trailing space is a disclosure_mismatch (exact text)")
        bad_disc2 = good(); bad_disc2["disclosure"] = DISCLOSURE.replace("not affiliated", "affiliated")
        r = o.check_saved_read(write_saved(td, "bad_disc2.json", bad_disc2), exp)
        check(statuses(r) == ["disclosure_mismatch"], "changed disclosure wording is a disclosure_mismatch")
        no_disc = good(); del no_disc["disclosure"]
        r = o.check_saved_read(write_saved(td, "no_disc.json", no_disc), exp)
        check(statuses(r) == ["missing_field"], "missing disclosure field is a missing_field finding")
        bad_repo = good(); bad_repo["repository"] = "OakAgentKit/other"
        r = o.check_saved_read(write_saved(td, "bad_repo.json", bad_repo), exp)
        check(statuses(r) == ["repository_mismatch"], "wrong repository is a repository_mismatch finding")
        bad_pkg = good(); bad_pkg["package"] = "@oakagentkit/other"
        r = o.check_saved_read(write_saved(td, "bad_pkg.json", bad_pkg), exp)
        check(statuses(r) == ["package_mismatch"], "wrong package is a package_mismatch finding")
        empty = good(); empty["declarations"] = []
        r = o.check_saved_read(write_saved(td, "empty.json", empty), exp)
        check(statuses(r) == ["empty_declarations"] and not r["ok"], "empty declarations is an empty_declarations finding")
        dup = good(); dup["declarations"] = [{"name": "a"}, {"name": "a"}]
        r = o.check_saved_read(write_saved(td, "dup.json", dup), exp)
        check(statuses(r) == ["duplicate_declaration"] and r["declaration_count"] == 1, "duplicate declaration is flagged once and counted once")
        bad_decl = good(); bad_decl["declarations"] = [{"kind": "function"}]
        r = o.check_saved_read(write_saved(td, "bad_decl.json", bad_decl), exp)
        check("invalid_declaration" in statuses(r), "declaration without a name is an invalid_declaration finding")
        bad_kind = good(); bad_kind["declarations"] = [{"name": "x", "kind": "mystery"}]
        r = o.check_saved_read(write_saved(td, "bad_kind.json", bad_kind), exp)
        check("invalid_declaration" in statuses(r), "declaration with an unknown kind is an invalid_declaration finding")
        as_dict = good(); as_dict["declarations"] = {"alpha": {"kind": "function"}, "beta": {}}
        r = o.check_saved_read(write_saved(td, "dict.json", as_dict), exp)
        check(r["ok"] and r["declarations"] == ["alpha", "beta"], "object-form declarations are accepted")
        strs = good(); strs["declarations"] = ["alpha", "beta"]
        r = o.check_saved_read(write_saved(td, "strs.json", strs), exp)
        check(r["ok"] and r["declaration_count"] == 2, "string-form declarations are accepted")
        crlf = td / "crlf.txt"
        crlf.write_bytes(DISCLOSURE.replace("\n", "\r\n").encode("utf-8"))
        r = o.check_saved_read(saved, str(crlf))
        check(r["ok"], "CRLF in the expected disclosure file is normalised")
        invalid = td / "invalid.json"
        invalid.write_text("{not json", encoding="utf-8")
        rc, out = cli([str(invalid), "--expected-disclosure", exp])
        check(rc == 2 and "not valid JSON" in out, "CLI exits 2 on invalid JSON")
        rc, out = cli([str(td / "nope.json"), "--expected-disclosure", exp])
        check(rc == 2, "CLI exits 2 when the saved read is missing")
        rc, out = cli([saved, "--expected-disclosure", str(td / "nope.txt")])
        check(rc == 2, "CLI exits 2 when the expected disclosure is missing")
        rc, out = cli([saved])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without --expected-disclosure")
        rc, out = cli([])
        check(rc == 2, "CLI exits 2 with no arguments")
        rc, out = cli([saved, "--expected-disclosure", exp, "--bogus"])
        check(rc == 2, "CLI exits 2 on an unknown flag")
        rc, out = cli([saved, "--expected-disclosure", exp, "--expected-disclosure", exp])
        check(rc == 2, "CLI exits 2 on a duplicated --expected-disclosure")
        rc, out = cli([saved, "--expected-disclosure"])
        check(rc == 2, "CLI exits 2 on --expected-disclosure without a value")
        try:
            o.check_saved_read("", exp)
            check(False, "check_saved_read with empty path raises ValueError")
        except ValueError:
            check(True, "check_saved_read with empty path raises ValueError")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
