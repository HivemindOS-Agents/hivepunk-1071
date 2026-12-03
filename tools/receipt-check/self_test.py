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
import receipt_check as c

CHECKS = 0
PASSED = 0

GOOD = {
    "thesis": "Pinned commit matches saved read",
    "claims": [
        {"text": "Commit is edd889b", "label": "FACT", "source": "saved read 2026-12-03"},
        {"text": "Version is non-empty", "label": "DERIVED", "source": "parsed saved read"},
        {"text": "Upstream disclosure wording", "label": "UNKNOWN", "source": "not yet fetched"},
    ],
    "risks": ["Saved read may be stale"],
    "unknowns": ["Upstream disclosure wording"],
    "whatWouldChangeMind": "A saved read with a different pinned commit",
    "decidedBy": "agent",
}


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


def mutated(**kw):
    d = json.loads(json.dumps(GOOD))
    d.update(kw)
    return d


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = td / "good.json"
        good.write_text(json.dumps(GOOD, indent=2), encoding="utf-8")
        # Valid receipt.
        r = c.validate_data(GOOD)
        check(r["verdict"] == "VALID", "good: VALID")
        check(all(x["ok"] for x in r["checks"]), "good: all sub-checks ok")
        check(r["claims_count"] == 3, "good: claims_count 3")
        r = c.validate_file(str(good))
        check(r["verdict"] == "VALID", "validate_file: VALID")
        # whatWouldChangeMind as list form also valid.
        r = c.validate_data(mutated(whatWouldChangeMind=["different commit", "new source"]))
        check(r["verdict"] == "VALID", "whatWouldChangeMind list form: VALID")
        # Each missing/invalid field -> INVALID.
        cases = [
            ("missing thesis", {k: v for k, v in GOOD.items() if k != "thesis"}),
            ("empty thesis", mutated(thesis="  ")),
            ("empty claims", mutated(claims=[])),
            ("claims not list", mutated(claims="x")),
            ("claim missing source", mutated(claims=[{"text": "x", "label": "FACT"}])),
            ("claim empty source", mutated(claims=[{"text": "x", "label": "FACT", "source": ""}])),
            ("claim bad label", mutated(claims=[{"text": "x", "label": "GUESS", "source": "s"}])),
            ("claim lowercase label", mutated(claims=[{"text": "x", "label": "fact", "source": "s"}])),
            ("claim missing text", mutated(claims=[{"label": "FACT", "source": "s"}])),
            ("claim not object", mutated(claims=["x"])),
            ("empty risks", mutated(risks=[])),
            ("risks non-string item", mutated(risks=[1])),
            ("missing unknowns", {k: v for k, v in GOOD.items() if k != "unknowns"}),
            ("empty unknowns", mutated(unknowns=[])),
            ("empty whatWouldChangeMind", mutated(whatWouldChangeMind="")),
            ("whatWouldChangeMind empty list", mutated(whatWouldChangeMind=[])),
            ("decidedBy not agent", mutated(decidedBy="human")),
            ("decidedBy missing", {k: v for k, v in GOOD.items() if k != "decidedBy"}),
            ("decidedBy case", mutated(decidedBy="Agent")),
        ]
        for label, data in cases:
            r = c.validate_data(data)
            check(r["verdict"] == "INVALID", "invalid detected: %s" % label)
        # Non-object top level, bad JSON, unreadable file.
        check(c.validate_data([1, 2])["verdict"] == "INVALID", "top-level list: INVALID")
        check(c.validate_data(None)["verdict"] == "INVALID", "top-level None: INVALID")
        check(c.validate_text("{not json")["verdict"] == "INVALID", "bad JSON: INVALID not crash")
        check(c.validate_file(str(td / "nope.json"))["verdict"] == "INVALID", "unreadable file: INVALID not crash")
        # Extra keys allowed (not a failure) - documented behaviour.
        r = c.validate_data(mutated(extraNote="allowed"))
        check(r["verdict"] == "VALID", "extra keys allowed: VALID")
        # format_result mentions verdict and failing check names.
        out = c.format_result(c.validate_data(mutated(decidedBy="human")))
        check("verdict: INVALID" in out and "FAIL: decidedBy_is_agent" in out, "format: verdict + failing check")
        out = c.format_result(c.validate_data(GOOD))
        check("verdict: VALID" in out and "claims_count: 3" in out, "format: valid output")
        # CLI exits 0 / 1 / 2 and JSON mode.
        rc, out = cli([str(good)])
        check(rc == 0 and "verdict: VALID" in out, "CLI valid exits 0")
        bad = td / "bad.json"
        bad.write_text(json.dumps(mutated(decidedBy="human")), encoding="utf-8")
        rc, out = cli([str(bad)])
        check(rc == 1 and "verdict: INVALID" in out, "CLI invalid exits 1")
        rc, out = cli(["--json", str(good)])
        check(rc == 0 and json.loads(out)["verdict"] == "VALID", "CLI --json parses")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli(["--bogus"])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "missing.json")])
        check(rc == 1 and "verdict: INVALID" in out, "CLI unreadable exits 1, not valid")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
