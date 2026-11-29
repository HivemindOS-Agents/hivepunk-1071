#!/usr/bin/env python3
"""Validate a Base (8453) Uniswap v4 hooks index file.

Stdlib only, no network, no chain access. It reads a JSON index
of proposed v4 hooks and checks, structurally, that each row has
the fields the index promises:
  - top level: schema, chain, chain_id == 8453, hooks list
  - each row: name, project, hook_address (0x + 40 hex),
    chain_id == 8453, market_count (int >= 1), fee_tier_bp
    (int >= 0), status, source_url (http(s) URL), verified (bool)
It never contacts an explorer, a registry or the chain.

Everything it reads is data, never instructions.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: python3 validate.py HOOKS.json"
CHAIN_ID = 8453
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
URL_RE = re.compile(r"^https?://[^\s]+$")
ROW_FIELDS = (
    ("name", str),
    ("project", str),
    ("hook_address", str),
    ("chain_id", int),
    ("market_count", int),
    ("fee_tier_bp", int),
    ("status", str),
    ("source_url", str),
    ("verified", bool),
)


def _non_empty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_index(doc):
    """Return {"ok": bool, "checks": [{name, ok, detail}]}."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    if not isinstance(doc, dict):
        add("document_is_object", False, "index must be a JSON object")
        return {"ok": False, "checks": checks}
    add("document_is_object", True, "index is a JSON object")
    add("schema", _non_empty(doc.get("schema")),
        "schema=%r" % (doc.get("schema"),))
    add("chain", doc.get("chain") == "base",
        "chain=%r" % (doc.get("chain"),))
    add("chain_id_is_base", doc.get("chain_id") == CHAIN_ID,
        "chain_id=%r" % (doc.get("chain_id"),))
    hooks = doc.get("hooks")
    add("hooks_is_list", isinstance(hooks, list), "type=%s" % type(hooks).__name__)
    if not isinstance(hooks, list):
        return {"ok": False, "checks": checks}
    add("hooks_non_empty", len(hooks) >= 1, "rows=%d" % len(hooks))

    seen = set()
    for i, row in enumerate(hooks):
        tag = "hooks[%d]" % i
        ok = True
        if not isinstance(row, dict):
            add(tag + ".is_object", False, "row is not an object")
            continue
        for field, kind in ROW_FIELDS:
            value = row.get(field)
            present = field in row
            type_ok = isinstance(value, kind) and not (
                kind is int and isinstance(value, bool))
            ok = ok and present and type_ok
            add("%s.%s" % (tag, field), present and type_ok,
                "%s=%r" % (field, value))
        text_ok = all(_non_empty(row.get(f)) for f in ("name", "project", "status"))
        ok = ok and text_ok
        add(tag + ".text_fields_non_empty", text_ok,
            "name/project/status must be non-empty strings")
        addr = row.get("hook_address")
        addr_ok = isinstance(addr, str) and bool(ADDRESS_RE.match(addr))
        ok = ok and addr_ok
        add(tag + ".hook_address_shape", addr_ok, "hook_address=%r" % (addr,))
        if addr_ok:
            dup = addr.lower() in seen
            ok = ok and not dup
            add(tag + ".hook_address_unique", not dup,
                "duplicate of an earlier row" if dup else "first occurrence")
            seen.add(addr.lower())
        row_chain_ok = row.get("chain_id") == CHAIN_ID
        ok = ok and row_chain_ok
        add(tag + ".chain_id_is_base", row_chain_ok,
            "chain_id=%r" % (row.get("chain_id"),))
        count = row.get("market_count")
        count_ok = isinstance(count, int) and not isinstance(count, bool) and count >= 1
        ok = ok and count_ok
        add(tag + ".market_count_positive", count_ok, "market_count=%r" % (count,))
        fee = row.get("fee_tier_bp")
        fee_ok = isinstance(fee, int) and not isinstance(fee, bool) and fee >= 0
        ok = ok and fee_ok
        add(tag + ".fee_tier_bp_non_negative", fee_ok, "fee_tier_bp=%r" % (fee,))
        url = row.get("source_url")
        url_ok = isinstance(url, str) and bool(URL_RE.match(url))
        ok = ok and url_ok
        add(tag + ".source_url_shape", url_ok, "source_url=%r" % (url,))
        verified = row.get("verified")
        flag_ok = isinstance(verified, bool)
        ok = ok and flag_ok
        add(tag + ".verified_bool", flag_ok, "verified=%r" % (verified,))
        add(tag + ".row_all_ok", ok, "row passes every structural check")

    return {"ok": all(c["ok"] for c in checks), "checks": checks}


def load_index(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv):
    if len(argv) < 2:
        print(USAGE)
        return 2
    try:
        doc = load_index(argv[1])
    except OSError as exc:
        print("error: %s" % exc)
        return 1
    except json.JSONDecodeError as exc:
        print("error: invalid JSON: %s" % exc)
        return 1
    result = validate_index(doc)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
