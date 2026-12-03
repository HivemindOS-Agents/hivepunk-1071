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


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def good_release():
    return {"repo": c.PINNED_REPO, "pinned_commit": c.PINNED_COMMIT, "pinned_url": c.PINNED_URL}


def good_addon():
    return {"package": c.ADDON_PACKAGE, "pinned_commit": c.PINNED_COMMIT, "version": "0.1.0", "read_at": "2026-12-03", "files": ["package.json", "README.md"]}


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rel = write(td / "release.json", good_release())
        add = write(td / "addon.json", good_addon())
        r = c.check_files(str(rel), str(add))
        check(r["ok"] and r["verdict"] == "MATCH" and len(r["checks"]) == 10, "clean pair: MATCH, 10 checks")
        check(c.PINNED_URL == "https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned URL exact disclosure")
        # Wrong commit in release.
        bad = dict(good_release())
        bad["pinned_commit"] = "0" * 40
        bad["pinned_url"] = "https://github.com/OakAgentKit/oak@" + "0" * 40
        write(rel, bad)
        r = c.check_files(str(rel), str(add))
        check(not r["ok"] and r["verdict"] == "MISMATCH", "wrong release commit: MISMATCH")
        check([f["check"] for f in r["failed"]] == ["release.pinned_commit", "release.pinned_url", "cross.commit_match"], "wrong commit: failed checks named")
        # Wrong repo.
        bad = good_release()
        bad["repo"] = "OakAgentKit/other"
        write(rel, bad)
        r = c.check_files(str(rel), str(add))
        check(any(f["check"] == "release.repo" for f in r["failed"]), "wrong repo: release.repo fails")
        # Addon: wrong package.
        write(rel, good_release())
        bad = good_addon()
        bad["package"] = "@oakagentkit/other"
        write(add, bad)
        r = c.check_files(str(rel), str(add))
        check(any(f["check"] == "addon.package" for f in r["failed"]), "wrong addon package fails")
        # Addon: empty files / missing version.
        bad = good_addon()
        bad["files"] = []
        del bad["version"]
        write(add, bad)
        r = c.check_files(str(rel), str(add))
        names = [f["check"] for f in r["failed"]]
        check("addon.files_nonempty_strings" in names and "addon.version_nonempty" in names, "empty files and missing version fail")
        # Extra keys allowed (documented behaviour).
        good = good_addon()
        good["note"] = "extra"
        write(add, good)
        r = c.check_files(str(rel), str(add))
        check(r["ok"], "extra keys allowed")
        # Unreadable / invalid JSON.
        write(add, good_addon())
        r = c.check_files(str(td / "missing.json"), str(add))
        check(r["verdict"] == "UNREADABLE" and "release" in r["errors"], "missing release file: UNREADABLE")
        (td / "broken.json").write_text("{not json", encoding="utf-8")
        r = c.check_files(str(td / "broken.json"), str(add))
        check(r["verdict"] == "UNREADABLE", "invalid JSON: UNREADABLE")
        (td / "list.json").write_text("[]", encoding="utf-8")
        r = c.check_files(str(rel), str(td / "list.json"))
        check(r["verdict"] == "UNREADABLE" and "addon" in r["errors"], "non-object JSON: UNREADABLE")
        # Format and CLI.
        write(rel, good_release())
        out = c.format_result(c.check_files(str(rel), str(add)))
        check(out.startswith("verdict: MATCH") and "ok: cross.commit_match" in out, "format: verdict and checks")
        rc, out = cli([str(rel), str(add)])
        check(rc == 0 and "verdict: MATCH" in out, "CLI match exits 0")
        bad = good_addon()
        bad["pinned_commit"] = "f" * 40
        write(add, bad)
        rc, out = cli(["--json", str(rel), str(add)])
        check(rc == 1 and json.loads(out)["verdict"] == "MISMATCH", "CLI mismatch exits 1, --json parses")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without paths")
        rc, out = cli([str(rel)])
        check(rc == 2, "CLI exits 2 with one path")
        rc, out = cli(["--bogus", str(rel), str(add)])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "missing.json"), str(add)])
        check(rc == 1 and "UNREADABLE" in out, "CLI unreadable exits 1, not match")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
