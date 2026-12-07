#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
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


OK = {
    "claims": [
        {"label": "verified", "text": "Run passed 31 checks"},
        {"label": "verified", "text": "URL resolves"},
        {"label": "unverified", "text": "Owner will log SHA"},
        {"label": "disputed", "text": "Date on second page"},
    ]
}

BAD = {
    "claims": [
        {"label": "verified", "text": "Only valid one"},
        {"label": "mystery", "text": "Bad label"},
        {"label": "unverified"},
        "not-an-object",
    ]
}


def write_receipt(folder, data, name="2026-12-07-sample-receipt.json"):
    import json as _json
    research = Path(folder) / "research"
    research.mkdir(parents=True, exist_ok=True)
    p = research / name
    p.write_text(_json.dumps(data), encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok ---
        ok_path = write_receipt(td, OK)
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [], "ok receipt passes")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"] == {"total_claims": 4,
                               "by_label": {"verified": 2, "unverified": 1, "disputed": 1}},
              "summary counts by label and total")
        check(c.summarize_claims(OK) == r["summary"], "summarize_claims matches check_file")
        check(c.summarize_claims([1, 2]) == {"total_claims": 0,
                                             "by_label": {"verified": 0, "unverified": 0, "disputed": 0}},
              "summary on non-object is zeroes")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- summary on ok receipt ---
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_claims: 4" in txt and "verified: 2" in txt
              and "unverified: 1" in txt and "disputed: 1" in txt,
              "CLI --summary on ok receipt prints counts and total")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_claims: 4" in txt, "CLI --summary after path works")
        # --- bad receipt ---
        bad_path = write_receipt(td, BAD)
        r = c.check_file(bad_path)
        check(r["ok"] is False and "BAD_LABEL" in codes(r)
              and "BAD_CLAIM" in codes(r), "bad receipt is BAD_LABEL and BAD_CLAIM")
        check(r["summary"] == {"total_claims": 4,
                               "by_label": {"verified": 1, "unverified": 1, "disputed": 0}},
              "summary on bad receipt counts only valid labels, total counts all entries")
        # --- summary on bad receipt ---
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_claims: 4" in txt and "verified: 1" in txt
              and "unverified: 1" in txt and "disputed: 0" in txt
              and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad receipt prints counts, exit 1, no traceback")
        # summary on missing file still prints zeroes, exit 1
        rc, txt = cli(["--summary", str(Path(td) / "research" / "2026-12-07-missing.json")])
        check(rc == 1 and "total_claims: 0" in txt and "MISSING_FILE" in txt
              and "Traceback" not in txt, "CLI --summary missing file exit 1, zeroes, no traceback")
        # --- filename ---
        flat = Path(td) / "flat" / "research" / "sub"
        flat.mkdir(parents=True)
        import json as _json
        nested = flat / "2026-12-07-sample-receipt.json"
        nested.write_text(_json.dumps(OK), encoding="utf-8")
        r = c.check_file(nested)
        check(r["ok"] is False and "FILENAME" in codes(r),
              "path nested below research/ is FILENAME")
        plain = Path(td) / "2026-12-07-sample-receipt.json"
        plain.write_text(_json.dumps(OK), encoding="utf-8")
        r = c.check_file(plain)
        check(r["ok"] is False and "FILENAME" in codes(r),
              "path without research/ is FILENAME")
        # --- malformed json / non-object ---
        broken = Path(td) / "research" / "2026-12-07-broken.json"
        broken.write_text("{not json", encoding="utf-8")
        rc, txt = cli([str(broken)])
        check(rc == 1 and "BAD_JSON" in txt and "Traceback" not in txt,
              "CLI malformed exit 1, no traceback")
        nonobj = write_receipt(td, [1, 2], "2026-12-07-list.json")
        r = c.check_file(nonobj)
        check(r["ok"] is False and codes(r) == ["BAD_TYPE"],
              "non-object is BAD_TYPE, no crash")
        # --- usage ---
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help")
        rc, txt = cli(["--summary"])
        check(rc == 2, "CLI exits 2 on --summary alone")
        rc, txt = cli(["--summary", "--summary", str(ok_path)])
        check(rc == 2, "CLI exits 2 on duplicate --summary")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
