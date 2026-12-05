#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import x402_robinhood_claims_register as r

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = r.main(args)
    return rc, buf.getvalue()


def codes(findings):
    return [f["code"] for f in findings]


def main():
    check(r.PROTOCOL == "x402" and r.NETWORK == "robinhood", "protocol/network constants")
    check(r.validate_entries(r.EXAMPLE_ENTRIES) == [], "embedded example fixtures validate clean")
    reg = r.build_register(r.EXAMPLE_ENTRIES)
    check(reg["ok"] is True and reg["count"] == 2, "example register ok count 2")
    check([e["claim_id"] for e in reg["entries"]] == ["example-claim-001", "example-claim-002"], "entries sorted by claim_id")
    check(all(len(e["entry_hash"]) == 64 for e in reg["entries"]), "entry hashes are 64 hex")
    check(r.build_register(r.EXAMPLE_ENTRIES) == reg, "build is deterministic")
    text = r.render_register(reg)
    check(r.verify_text(text)["ok"] is True, "rendered register verifies clean")
    tampered = text.replace("example-subject-001", "example-subject-999", 1)
    check("hash_mismatch" in codes(r.verify_text(tampered)["findings"]), "tampered entry flagged by hash")
    reversed_text = "".join(reversed(text.splitlines(True)))
    check("not_sorted" in codes(r.verify_text(reversed_text)["findings"]), "unsorted register flagged")
    dup = [r.EXAMPLE_ENTRIES[0], r.EXAMPLE_ENTRIES[0]]
    check("duplicate_claim_id" in codes(r.build_register(dup)["findings"]), "duplicate claim_id flagged")
    bad = dict(r.EXAMPLE_ENTRIES[0], protocol="other")
    check("wrong_protocol" in codes(r.build_register([bad])["findings"]), "wrong protocol flagged")
    bad = dict(r.EXAMPLE_ENTRIES[0], network="other")
    check("wrong_network" in codes(r.build_register([bad])["findings"]), "wrong network flagged")
    bad = dict(r.EXAMPLE_ENTRIES[0], status="verified")
    check("verified_without_disclosure" in codes(r.build_register([bad])["findings"]), "verified without disclosure flagged")
    bad = dict(r.EXAMPLE_ENTRIES[0], claim_id="Bad ID!")
    check("bad_claim_id" in codes(r.build_register([bad])["findings"]), "bad claim_id flagged")
    check(codes(r.build_register([1])["findings"]) == ["not_an_object"], "non-object entry flagged without crash")
    check(codes(r.build_register("nope")["findings"]) == ["not_a_list"], "non-list entries flagged without crash")
    check("parse_error" in codes(r.verify_text("{not json\n")["findings"]), "bad JSONL line flagged")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        import json
        entries_file = td / "entries.json"
        entries_file.write_text(json.dumps(r.EXAMPLE_ENTRIES), encoding="utf-8")
        out = td / "register.jsonl"
        rc, txt = cli([str(entries_file), str(out)])
        check(rc == 0 and "ok: true" in txt and out.is_file(), "CLI build exit 0 and writes file")
        on_disk = out.read_text(encoding="utf-8")
        check(on_disk == text, "CLI register on disk matches rendered")
        rc, txt = cli(["--verify", str(out)])
        check(rc == 0 and "ok: true" in txt, "CLI verify exit 0")
        bad_out = td / "bad.jsonl"
        bad_out.write_text(tampered, encoding="utf-8")
        rc, txt = cli(["--verify", str(bad_out)])
        check(rc == 1 and "hash_mismatch" in txt, "CLI verify exit 1 on tamper")
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["--verify"])
        check(rc == 2, "CLI exits 2 on verify without file")
        rc, txt = cli([str(td / "missing.json"), str(out)])
        check(rc == 1, "CLI exits 1 on missing entries file")
        rc, txt = cli(["--bogus", str(out)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
