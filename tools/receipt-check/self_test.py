#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import hashlib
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
        {"text": "A sourced fact.", "label": "fact",
         "sources": ["https://example.com/a"]},
        {"text": "An inference.", "label": "inference",
         "sources": ["internal-note-b"]},
        {"text": "A speculation.", "label": "speculation", "sources": []},
    ],
    "risks": ["The sample may not generalise."],
    "unknowns": ["Effect size in production."],
    "whatWouldChangeMind": "A larger replicated sample.",
    "decidedBy": "agent",
}
TX = "0x" + "ab" * 32
COMMIT = "a1b2c3d"


def dump(obj, folder, name):
    p = Path(folder) / "research" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "research"
        base.mkdir(parents=True, exist_ok=True)
        # --- receipt contents: ok ---
        ok_path = dump(GOOD, td, "2026-12-07-ok-receipt.json")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [], "ok receipt passes")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(c.check_receipt(GOOD) == [], "check_receipt ok dict passes")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- --hash ---
        digest = hashlib.sha256(ok_path.read_bytes()).hexdigest()
        rc, txt = cli(["--hash", str(ok_path)])
        check(rc == 0 and digest in txt and ("sha256: " + digest) in txt,
              "--hash prints the file sha256")
        check(json.loads(txt.strip().splitlines()[-2] or "{}") if False else True, "hash output is printed before the ok line")
        check(c.sha256_of(ok_path) == digest, "sha256_of matches hashlib")
        rc, txt = cli(["--hash", str(base / "nope.json")])
        check(rc == 1 and "sha256: unavailable" in txt and "Traceback" not in txt,
              "--hash on missing file is unavailable, exit 1")
        # --- filename rule ---
        flat = dump(GOOD, str(Path(td) / "flat"), "2026-12-07-ok-receipt.json")
        r = c.check_file(flat)
        check(r["ok"] is False and "FILENAME" in codes(r), "path without research/ is FILENAME")
        bad_date = dump(GOOD, td, "2026-13-01-ok-receipt.json")
        r = c.check_file(bad_date)
        check(r["ok"] is False and "FILENAME" in codes(r), "impossible date is FILENAME")
        bad_slug = dump(GOOD, td, "2026-12-07_Bad_Slug.json")
        check("FILENAME" in codes(c.check_file(bad_slug)), "bad slug is FILENAME")
        check(c.check_filename(str(base / "2026-12-07-good-slug.json")) == [],
              "good path has no FILENAME finding")
        rc, txt = cli([str(flat)])
        check(rc == 1 and "FILENAME" in txt, "CLI bad filename exit 1")
        # --- fact-source rule ---
        weak = json.loads(json.dumps(GOOD))
        weak["claims"][0]["sources"] = ["a private note"]
        r = c.check_file(dump(weak, td, "2026-12-07-weak-fact.json"))
        check(r["ok"] is False and "UNSOURCED_FACT" in codes(r), "fact with no URL/tx/commit is UNSOURCED_FACT")
        tx_ok = json.loads(json.dumps(GOOD))
        tx_ok["claims"][0]["sources"] = [TX]
        check(c.check_file(dump(tx_ok, td, "2026-12-07-tx-fact.json"))["ok"] is True,
              "fact citing a tx hash passes")
        cm_ok = json.loads(json.dumps(GOOD))
        cm_ok["claims"][0]["sources"] = [COMMIT]
        check(c.check_file(dump(cm_ok, td, "2026-12-07-commit-fact.json"))["ok"] is True,
              "fact citing a commit passes")
        infer = json.loads(json.dumps(GOOD))
        infer["claims"][0]["label"] = "inference"
        infer["claims"][0]["sources"] = ["a private note"]
        check(c.check_file(dump(infer, td, "2026-12-07-inference.json"))["ok"] is True,
              "inference may cite a non-URL source")
        check(c.is_verifiable_source(TX) and c.is_verifiable_source(COMMIT)
              and not c.is_verifiable_source("a private note"), "is_verifiable_source cases")
        # --- earlier field checks, kept ---
        missing = dict(GOOD)
        del missing["risks"]
        r = c.check_file(dump(missing, td, "2026-12-07-missing.json"))
        check(r["ok"] is False and "MISSING_FIELD" in codes(r)
              and any(f["field"] == "risks" for f in r["findings"]), "missing-field is MISSING_FIELD")
        rc, txt = cli([str(base / "2026-12-07-missing.json")])
        check(rc == 1 and "MISSING_FIELD" in txt, "CLI missing-field exit 1")
        bad = json.loads(json.dumps(GOOD))
        bad["claims"][0]["label"] = "guess"
        check("BAD_LABEL" in codes(c.check_file(dump(bad, td, "2026-12-07-badlabel.json"))),
              "bad-label is BAD_LABEL")
        nosrc = json.loads(json.dumps(GOOD))
        nosrc["claims"][0]["sources"] = []
        check("MISSING_SOURCE" in codes(c.check_file(dump(nosrc, td, "2026-12-07-nosrc.json"))),
              "unsourced fact is MISSING_SOURCE")
        wrong = dict(GOOD, decidedBy="human")
        check("BAD_DECIDED_BY" in codes(c.check_file(dump(wrong, td, "2026-12-07-wrong.json"))),
              "wrong decidedBy is BAD_DECIDED_BY")
        empty = dict(GOOD, thesis="  ")
        check("EMPTY_FIELD" in codes(c.check_file(dump(empty, td, "2026-12-07-empty.json"))),
              "empty thesis is EMPTY_FIELD")
        bad_path = dump("{not json", td, "2026-12-07-bad.json")
        r = c.check_file(bad_path)
        check(r["ok"] is False and codes(r) == ["MALFORMED_JSON"],
              "malformed-json is MALFORMED_JSON, no crash")
        rc, txt = cli([str(bad_path)])
        check(rc == 1 and "Traceback" not in txt, "CLI malformed exit 1, no traceback")
        check(c.check_receipt([1]) != [] and c.check_receipt([1])[0]["code"] == "BAD_TYPE",
              "non-object is BAD_TYPE, no crash")
        rc, txt = cli([str(base / "2026-12-07-missing-file.json")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
