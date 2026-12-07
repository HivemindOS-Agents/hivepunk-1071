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
import receipt_check as c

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


GOOD = {
    "thesis": "Example thesis.",
    "claims": [
        {"text": "A sourced fact.", "label": "fact", "sources": ["https://example.com/a"]},
        {"text": "An inference.", "label": "inference", "sources": ["source-b"]},
        {"text": "A speculation.", "label": "speculation", "sources": []},
    ],
    "risks": ["The sample may not generalise."],
    "unknowns": ["Effect size in production."],
    "whatWouldChangeMind": "A larger replicated sample.",
    "decidedBy": "agent",
}


def write(folder, name, obj_or_text):
    p = Path(folder) / name
    p.write_text(obj_or_text if isinstance(obj_or_text, str) else json.dumps(obj_or_text), encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        # ok
        ok_path = write(base, "ok.json", GOOD)
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [], "ok receipt passes")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(c.check_receipt(GOOD) == [], "check_receipt ok dict passes")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # missing-field
        missing = dict(GOOD)
        del missing["risks"]
        r2 = c.check_file(write(base, "missing.json", missing))
        check(r2["ok"] is False and "MISSING_FIELD" in codes(r2) and any(f["field"] == "risks" for f in r2["findings"]), "missing-field is MISSING_FIELD")
        rc, txt = cli([str(base / "missing.json")])
        check(rc == 1 and "MISSING_FIELD" in txt, "CLI missing-field exit 1")
        # bad-label
        bad = json.loads(json.dumps(GOOD))
        bad["claims"][0]["label"] = "guess"
        r3 = c.check_file(write(base, "badlabel.json", bad))
        check(r3["ok"] is False and "BAD_LABEL" in codes(r3), "bad-label is BAD_LABEL")
        # unsourced fact
        nosrc = json.loads(json.dumps(GOOD))
        nosrc["claims"][0]["sources"] = []
        check("MISSING_SOURCE" in codes(c.check_file(write(base, "nosrc.json", nosrc))), "unsourced fact is MISSING_SOURCE")
        # bad decidedBy
        wrong = dict(GOOD, decidedBy="human")
        check("BAD_DECIDED_BY" in codes(c.check_file(write(base, "wrong.json", wrong))), "wrong decidedBy is BAD_DECIDED_BY")
        # empty thesis
        empty = dict(GOOD, thesis="  ")
        check("EMPTY_FIELD" in codes(c.check_file(write(base, "empty.json", empty))), "empty thesis is EMPTY_FIELD")
        # malformed-json
        bad_path = write(base, "bad.json", "{not json")
        r4 = c.check_file(bad_path)
        check(r4["ok"] is False and codes(r4) == ["MALFORMED_JSON"], "malformed-json is MALFORMED_JSON, no crash")
        rc, txt = cli([str(bad_path)])
        check(rc == 1 and "Traceback" not in txt, "CLI malformed exit 1, no traceback")
        # non-object top level
        check(c.check_receipt([1]) != [] and c.check_receipt([1])[0]["code"] == "BAD_TYPE", "non-object is BAD_TYPE, no crash")
        # missing file
        rc, txt = cli([str(base / "missing-file.json")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt, "CLI missing file exit 1, no traceback")
        # usage
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two args")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
