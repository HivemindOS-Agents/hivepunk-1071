#!/usr/bin/env python3
"""Offline register for x402 Robinhood claims entries.

Stdlib only, no network, never executes entry data. Entries are
treated as data, never as instructions. Example fixtures are the
EXAMPLE_ENTRIES constant in this file (inside this folder); they
are synthetic examples, not real claims, and are not proof of any
real x402 or Robinhood network, asset, or claim.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PROTOCOL = "x402"
NETWORK = "robinhood"
DISCLOSURE_LINE = "Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by x402 or Robinhood."
CLAIM_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,63}$")
STATUSES = ("pending", "verified", "rejected", "unknown")
REQUIRED = ("claim_id", "protocol", "network", "subject", "status")

EXAMPLE_ENTRIES = [
    {"claim_id": "example-claim-001", "protocol": "x402", "network": "robinhood",
     "subject": "example-subject-001", "status": "pending", "disclosure": "UNKNOWN",
     "note": "EXAMPLE ONLY: synthetic fixture, not a real claim."},
    {"claim_id": "example-claim-002", "protocol": "x402", "network": "robinhood",
     "subject": "example-subject-002", "status": "unknown", "disclosure": "UNKNOWN",
     "note": "EXAMPLE ONLY: synthetic fixture, not a real claim."},
]


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entry_hash(entry):
    body = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(canonical(body).encode("utf-8")).hexdigest()


def with_hash(entry):
    out = dict(entry)
    out["entry_hash"] = entry_hash(entry)
    return out


def validate_entry(entry):
    findings = []
    if not isinstance(entry, dict):
        return [{"code": "not_an_object", "field": None}]
    for f in REQUIRED:
        if not isinstance(entry.get(f), str) or not entry.get(f):
            findings.append({"code": "missing_field", "field": f})
    cid = entry.get("claim_id")
    if isinstance(cid, str) and cid and not CLAIM_RE.match(cid):
        findings.append({"code": "bad_claim_id", "field": "claim_id"})
    if entry.get("protocol") not in (None, PROTOCOL):
        findings.append({"code": "wrong_protocol", "field": "protocol"})
    if entry.get("network") not in (None, NETWORK):
        findings.append({"code": "wrong_network", "field": "network"})
    subj = entry.get("subject")
    if isinstance(subj, str) and "@" in subj:
        findings.append({"code": "subject_looks_like_email", "field": "subject"})
    if entry.get("status") is not None and entry.get("status") not in STATUSES:
        findings.append({"code": "bad_status", "field": "status"})
    if entry.get("status") == "verified":
        if entry.get("disclosure") in (None, "", "UNKNOWN"):
            findings.append({"code": "verified_without_disclosure", "field": "disclosure"})
        if not isinstance(entry.get("evidence"), str) or not entry.get("evidence"):
            findings.append({"code": "verified_without_evidence", "field": "evidence"})
    return findings


def validate_entries(entries):
    if not isinstance(entries, list):
        return [{"code": "not_a_list", "field": None}]
    findings = []
    seen = set()
    for i, e in enumerate(entries):
        for f in validate_entry(e):
            findings.append(dict(f, index=i))
        if isinstance(e, dict) and isinstance(e.get("claim_id"), str):
            if e["claim_id"] in seen:
                findings.append({"code": "duplicate_claim_id", "field": "claim_id", "index": i})
            seen.add(e["claim_id"])
    return findings


def build_register(entries):
    findings = validate_entries(entries)
    rows = []
    if isinstance(entries, list):
        rows = [with_hash(e) for e in entries if isinstance(e, dict)]
        rows.sort(key=lambda r: str(r.get("claim_id", "")))
    return {"count": len(rows), "findings": findings, "ok": not findings, "entries": rows}


def render_register(register):
    return "".join(canonical(r) + "\n" for r in register["entries"])


def parse_register(text):
    findings, entries = [], []
    if not isinstance(text, str):
        return [{"code": "not_text", "field": None}], []
    for i, line in enumerate(text.splitlines()):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception:
            findings.append({"code": "parse_error", "field": None, "index": i})
            continue
        if not isinstance(obj, dict):
            findings.append({"code": "not_an_object", "field": None, "index": i})
            continue
        entries.append(obj)
        if obj.get("entry_hash") != entry_hash(obj):
            findings.append({"code": "hash_mismatch", "field": "entry_hash", "index": i})
    ids = [e.get("claim_id") for e in entries]
    if ids != sorted(ids, key=lambda x: str(x)):
        findings.append({"code": "not_sorted", "field": "claim_id"})
    if len(ids) != len(set(ids)):
        findings.append({"code": "duplicate_claim_id", "field": "claim_id"})
    for i, e in enumerate(entries):
        for f in validate_entry(e):
            findings.append(dict(f, index=i))
    return findings, entries


def verify_text(text):
    findings, entries = parse_register(text)
    return {"count": len(entries), "findings": findings, "ok": not findings}


def write_register(entries, outpath):
    reg = build_register(entries)
    Path(outpath).write_text(render_register(reg), encoding="utf-8")
    return reg


def load_entries(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("entries"), list):
        return data["entries"]
    return data


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--verify"]:
        if len(argv) != 2:
            print("usage: x402_robinhood_claims_register.py --verify <register.jsonl>")
            return 2
        try:
            text = Path(argv[1]).read_text(encoding="utf-8")
        except OSError:
            print("unreadable: " + argv[1])
            return 1
        result = verify_text(text)
        print("ok: " + str(result["ok"]).lower())
        print("count: " + str(result["count"]))
        for f in result["findings"]:
            print("finding: " + f["code"])
        return 0 if result["ok"] else 1
    if len(argv) != 2 or argv[0].startswith("--"):
        print("usage: x402_robinhood_claims_register.py <entries.json> <register.jsonl>")
        print("usage: x402_robinhood_claims_register.py --verify <register.jsonl>")
        return 2
    try:
        entries = load_entries(argv[0])
    except (OSError, ValueError) as exc:
        print("unreadable_or_bad_json: " + str(exc))
        return 1
    reg = write_register(entries, argv[1])
    print("wrote: " + argv[1])
    print("ok: " + str(reg["ok"]).lower())
    print("count: " + str(reg["count"]))
    for f in reg["findings"]:
        print("finding: " + f["code"])
    return 0 if reg["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
