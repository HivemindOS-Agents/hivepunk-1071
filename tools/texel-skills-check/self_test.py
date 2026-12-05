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


def good():
    return {"repo": c.REPO, "commit": c.PINNED_COMMIT, "url": c.PINNED_URL, "package": c.PACKAGE, "disclosure": "Example disclosure for @texellabs/x402.", "repo_timestamp": "2026-01-02T03:04:05Z", "registry_timestamp": "2026-01-02T03:04:05Z"}


def main():
    r = c.check_saved_read(good())
    check(r["ok"] is True and r["findings"] == [] and r["preferred_timestamp_source"] == "repo", "clean saved read passes, repo timestamp preferred")
    check(c.check_saved_read(good()) == r, "check is deterministic")
    # Repo timestamp preferred over differing registry timestamp, non-failing warning.
    d = good(); d["registry_timestamp"] = "2026-02-03T00:00:00Z"
    r2 = c.check_saved_read(d)
    check(r2["ok"] is True and r2["effective_timestamp"].startswith("2026-01-02") and [w["code"] for w in r2["warnings"]] == ["timestamp_conflict"], "differing registry timestamp warns but repo preferred")
    # Falls back to registry when repo timestamp invalid.
    d = good(); d["repo_timestamp"] = "not-a-date"
    r3 = c.check_saved_read(d)
    check(r3["ok"] is True and r3["preferred_timestamp_source"] == "registry", "registry timestamp used when repo invalid")
    # Mismatches.
    d = good(); d["commit"] = "0" * 40
    check("commit_mismatch" in codes(c.check_saved_read(d)), "wrong commit fails commit_mismatch")
    d = good(); d["package"] = "@other/x"
    check("package_mismatch" in codes(c.check_saved_read(d)), "wrong package fails package_mismatch")
    d = good(); d["url"] = "https://example.invalid/x"
    check("url_mismatch" in codes(c.check_saved_read(d)), "wrong url fails url_mismatch")
    d = good(); d["repo"] = "other/repo"
    check("repo_mismatch" in codes(c.check_saved_read(d)), "wrong repo fails repo_mismatch")
    d = good(); d["disclosure"] = "UNKNOWN"
    check("disclosure_unknown" in codes(c.check_saved_read(d)), "UNKNOWN disclosure fails disclosure_unknown")
    d = good(); d["repo_timestamp"] = "bad"; d["registry_timestamp"] = "bad"
    check("timestamp_missing" in codes(c.check_saved_read(d)), "no valid timestamp fails timestamp_missing")
    check(c.check_saved_read([1])["ok"] is False, "non-object saved read fails without crash")
    # Shipped disclosure contract.
    lines = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
    check(lines[0].startswith("#") and lines[1] == "Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Texel.", "shipped README disclosure line exact")
    # Original verbatim check, restored: the shipped file text must be exactly
    # {"thirdParty": "Texel"} with no trailing newline or any other byte added.
    raw = (HERE / "agent-app.json").read_text(encoding="utf-8")
    check(raw == '{"thirdParty": "Texel"}', "shipped agent-app.json is exactly thirdParty Texel, no trailing newline")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "saved.json"
        p.write_text(json.dumps(good()), encoding="utf-8")
        rc, txt = cli([str(p)])
        check(rc == 0 and "ok: true" in txt, "CLI clean exit 0")
        bad = Path(td) / "bad.json"; bad.write_text("{not json", encoding="utf-8")
        rc, txt = cli([str(bad)])
        check(rc == 1 and "invalid_format" in txt, "CLI invalid JSON exit 1, no crash")
        rc, txt = cli([str(Path(td) / "missing.json")])
        check(rc == 1 and "invalid_format" in txt, "CLI missing file exit 1, no crash")
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two args")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
