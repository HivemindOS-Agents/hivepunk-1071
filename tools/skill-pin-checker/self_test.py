#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only.

Reproduces the reported failure: a clean pinned folder with no
package.json has npm_hooks=UNKNOWN, yet must be ok=True.
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import skill_pin_check as s

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = s.main(args)
    return rc, buf.getvalue()


def make_clean(root):
    d = Path(root) / "clean-pin"
    d.mkdir(parents=True)
    (d / "pinned.txt").write_text(s.PINNED_COMMIT + "\n", encoding="utf-8")
    (d / "README.md").write_text("# clean-pin\n" + s.DISCLOSURE_LINE + "\n", encoding="utf-8")
    return d


def main():
    with tempfile.TemporaryDirectory() as td:
        clean = make_clean(td)
        r = s.check_folder(clean)
        check(r["checks"]["npm_hooks"]["status"] == "UNKNOWN", "clean-pin npm_hooks is UNKNOWN (no package.json)")
        check(r["checks"]["pinned_commit"]["status"] == "PASS", "clean-pin pinned_commit PASS")
        check(r["checks"]["disclosure"]["status"] == "PASS", "clean-pin disclosure PASS")
        check(r["ok"] is True, "clean-pin ok=True despite npm_hooks=UNKNOWN (the fix)")
        check(s.check_folder(clean) == r, "check is deterministic")
        rc, txt = cli([str(clean)])
        check(rc == 0 and "ok: true" in txt and '"npm_hooks"' in txt, "CLI clean-pin exit 0")
        # Wrong commit must still fail.
        bad = Path(td) / "bad-pin"
        bad.mkdir()
        (bad / "pinned.txt").write_text("0" * 40 + "\n", encoding="utf-8")
        (bad / "README.md").write_text(s.DISCLOSURE_LINE + "\n", encoding="utf-8")
        r2 = s.check_folder(bad)
        check(r2["checks"]["pinned_commit"]["status"] == "FAIL" and r2["ok"] is False, "wrong commit still fails")
        # Hooks found must still fail.
        hooked = make_clean(Path(td) / "sub") if False else None
        hooked = Path(td) / "hooked"
        hooked.mkdir()
        (hooked / "pinned.txt").write_text(s.PINNED_COMMIT + "\n", encoding="utf-8")
        (hooked / "README.md").write_text(s.DISCLOSURE_LINE + "\n", encoding="utf-8")
        (hooked / "package.json").write_text(json.dumps({"name": "x", "scripts": {"postinstall": "echo hi"}}), encoding="utf-8")
        r3 = s.check_folder(hooked)
        check(r3["checks"]["npm_hooks"]["status"] == "FOUND" and r3["ok"] is False, "npm hooks FOUND still fails")
        # package.json with no hooks: NONE and ok.
        plain = Path(td) / "plain"
        plain.mkdir()
        (plain / "pinned.txt").write_text(s.PINNED_COMMIT + "\n", encoding="utf-8")
        (plain / "README.md").write_text(s.DISCLOSURE_LINE + "\n", encoding="utf-8")
        (plain / "package.json").write_text(json.dumps({"name": "x", "scripts": {"test": "echo ok"}}), encoding="utf-8")
        r4 = s.check_folder(plain)
        check(r4["checks"]["npm_hooks"]["status"] == "NONE" and r4["ok"] is True, "no-hook package.json is NONE and ok")
        # Missing disclosure must still fail.
        nodisc = Path(td) / "nodisc"
        nodisc.mkdir()
        (nodisc / "pinned.txt").write_text(s.PINNED_COMMIT + "\n", encoding="utf-8")
        (nodisc / "README.md").write_text("# no disclosure\n", encoding="utf-8")
        check(s.check_folder(nodisc)["ok"] is False, "missing disclosure still fails")
        check(s.check_folder(Path(td) / "missing")["ok"] is False, "missing folder fails without crash")
        rc, txt = cli([str(bad)])
        check(rc == 1 and "ok: false" in txt, "CLI bad-pin exit 1")
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two args")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
