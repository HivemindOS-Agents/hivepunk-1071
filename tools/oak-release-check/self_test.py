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


def make(root, readme=None, agent=None):
    d = Path(root)
    d.mkdir(parents=True, exist_ok=True)
    if readme is not None:
        (d / "README.md").write_text(readme, encoding="utf-8")
    if agent is not None:
        (d / "agent-app.json").write_text(agent, encoding="utf-8")
    return d


GOOD_README = "# oak-release-check\n" + c.DISCLOSURE_LINE + "\n\nBody.\n"
GOOD_AGENT = json.dumps({"thirdParty": "Oak"})


def main():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        clean = make(base / "clean", GOOD_README, GOOD_AGENT)
        r = c.check_folder(clean)
        check(r["ok"] is True and r["findings"] == [], "clean folder passes")
        check(c.check_folder(clean) == r, "check is deterministic")
        check((HERE / "agent-app.json").read_text(encoding="utf-8") == '{\"thirdParty\": \"Oak\"}', "shipped agent-app.json is exactly thirdParty Oak")
        shipped = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
        check(shipped[1] == c.DISCLOSURE_LINE, "shipped README line under title is exact disclosure")
        rc, txt = cli([str(clean)])
        check(rc == 0 and "ok: true" in txt, "CLI clean exit 0")
        # Wrong disclosure line -> INVALID_FORMAT (the bug case).
        wrong = make(base / "wrong", "# t\nUnofficial. Made by an AI agent.\n", GOOD_AGENT)
        r2 = c.check_folder(wrong)
        check(r2["ok"] is False and codes(r2) == ["INVALID_FORMAT"] and r2["findings"][0]["field"] == "README.md", "wrong disclosure is INVALID_FORMAT")
        # Blank/wrong order: disclosure not first under title.
        offset = make(base / "offset", "# t\n\n" + c.DISCLOSURE_LINE + "\n", GOOD_AGENT)
        check("INVALID_FORMAT" in codes(c.check_folder(offset)), "disclosure not first under title is INVALID_FORMAT")
        # Missing agent-app.json.
        noagent = make(base / "noagent", GOOD_README, None)
        r3 = c.check_folder(noagent)
        check(r3["ok"] is False and codes(r3) == ["INVALID_FORMAT"] and r3["findings"][0]["field"] == "agent-app.json", "missing agent-app.json is INVALID_FORMAT")
        # Wrong thirdParty.
        wrongparty = make(base / "wrongparty", GOOD_README, json.dumps({"thirdParty": "Other"}))
        check("INVALID_FORMAT" in codes(c.check_folder(wrongparty)), "wrong thirdParty is INVALID_FORMAT")
        # Invalid JSON and non-object.
        badjson = make(base / "badjson", GOOD_README, "{not json")
        check("INVALID_FORMAT" in codes(c.check_folder(badjson)), "invalid agent-app.json is INVALID_FORMAT, no crash")
        nonobj = make(base / "nonobj", GOOD_README, json.dumps([1]))
        check("INVALID_FORMAT" in codes(c.check_folder(nonobj)), "non-object agent-app.json is INVALID_FORMAT, no crash")
        # Missing README.
        noreadme = make(base / "noreadme", None, GOOD_AGENT)
        check("INVALID_FORMAT" in codes(c.check_folder(noreadme)), "missing README is INVALID_FORMAT, no crash")
        check(c.check_folder(base / "missing")["ok"] is False, "missing folder fails without crash")
        rc, txt = cli([str(wrong)])
        check(rc == 1 and "ok: false" in txt and "INVALID_FORMAT" in txt, "CLI wrong exit 1")
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two args")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
