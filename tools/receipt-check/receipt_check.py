#!/usr/bin/env python3
"""Offline validator for a research receipt JSON.

A receipt is a JSON object with these required keys:
  thesis: non-empty string (the claim being decided)
  claims: non-empty list of claim objects, each with
          text: non-empty string
          label: one of FACT, DERIVED, UNKNOWN
          source: non-empty string
  risks: non-empty list of non-empty strings
  unknowns: non-empty list of non-empty strings
  whatWouldChangeMind: non-empty string, or non-empty
          list of non-empty strings
  decidedBy: exactly "agent"

Stdlib only, no network, read-only. Exit: 0 valid,
1 invalid or unreadable input, 2 usage error.

Usage: python3 receipt_check.py PATH [--json]
"""
import json
import sys
from pathlib import Path

LABELS = ("FACT", "DERIVED", "UNKNOWN")
REQUIRED_KEYS = ("thesis", "claims", "risks", "unknowns", "whatWouldChangeMind", "decidedBy")


def _nonempty_str(v):
    return isinstance(v, str) and v.strip() != ""


def _nonempty_str_list(v):
    return (isinstance(v, list) and len(v) > 0
            and all(_nonempty_str(x) for x in v))


def _check(name, ok, actual=""):
    return {"name": name, "ok": bool(ok), "actual": actual}


def validate_data(data):
    """Validate parsed receipt data; return {verdict, checks}."""
    checks = []
    if not isinstance(data, dict):
        checks.append(_check("top_level_object", False, type(data).__name__))
        return {"verdict": "INVALID", "checks": checks}
    for key in REQUIRED_KEYS:
        checks.append(_check("present:%s" % key, key in data,
                             "present" if key in data else "<missing>"))
    checks.append(_check("thesis_nonempty", _nonempty_str(data.get("thesis")),
                         repr(data.get("thesis"))[:80]))
    claims = data.get("claims")
    claims_ok = isinstance(claims, list) and len(claims) > 0
    checks.append(_check("claims_nonempty_list", claims_ok,
                         "list of %d" % len(claims) if isinstance(claims, list) else type(claims).__name__))
    if claims_ok:
        for i, claim in enumerate(claims):
            prefix = "claims[%d]" % i
            if not isinstance(claim, dict):
                checks.append(_check(prefix + "_object", False, type(claim).__name__))
                continue
            checks.append(_check(prefix + "_text_nonempty", _nonempty_str(claim.get("text")),
                                 repr(claim.get("text"))[:60]))
            checks.append(_check(prefix + "_label_valid", claim.get("label") in LABELS,
                                 repr(claim.get("label"))))
            checks.append(_check(prefix + "_source_nonempty", _nonempty_str(claim.get("source")),
                                 repr(claim.get("source"))[:60]))
            checks.append(_check(prefix + "_all_fields", 
                                 _nonempty_str(claim.get("text")) and claim.get("label") in LABELS and _nonempty_str(claim.get("source")), ""))
    checks.append(_check("risks_nonempty_list", _nonempty_str_list(data.get("risks")),
                         repr(data.get("risks"))[:80]))
    checks.append(_check("unknowns_nonempty_list", _nonempty_str_list(data.get("unknowns")),
                         repr(data.get("unknowns"))[:80]))
    wwcm = data.get("whatWouldChangeMind")
    wwcm_ok = _nonempty_str(wwcm) or _nonempty_str_list(wwcm)
    checks.append(_check("whatWouldChangeMind_nonempty", wwcm_ok, repr(wwcm)[:80]))
    checks.append(_check("decidedBy_is_agent", data.get("decidedBy") == "agent",
                         repr(data.get("decidedBy"))))
    verdict = "VALID" if all(c["ok"] for c in checks) else "INVALID"
    return {"verdict": verdict, "checks": checks,
            "thesis": data.get("thesis", ""),
            "claims_count": len(claims) if isinstance(claims, list) else 0,
            "decidedBy": data.get("decidedBy", "")}


def validate_text(text):
    try:
        data = json.loads(text)
    except (ValueError, TypeError) as exc:
        return {"verdict": "INVALID",
                "checks": [_check("json_parse", False, str(exc))],
                "thesis": "", "claims_count": 0, "decidedBy": ""}
    return validate_data(data)


def validate_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return {"verdict": "INVALID",
                "checks": [_check("read", False, "%s: %s" % (type(exc).__name__, exc))],
                "thesis": "", "claims_count": 0, "decidedBy": ""}
    return validate_text(text)


def format_result(result):
    lines = ["verdict: %s" % result["verdict"],
             "thesis: %s" % result.get("thesis", ""),
             "claims_count: %s" % result.get("claims_count", 0),
             "decidedBy: %s" % result.get("decidedBy", "")]
    for c in result["checks"]:
        lines.append("%s: %s%s" % ("ok" if c["ok"] else "FAIL", c["name"],
                                   (": " + c["actual"]) if c.get("actual") else ""))
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    path, as_json = None, False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-") and path is None:
            path = a
        else:
            print("usage: python3 receipt_check.py PATH [--json]")
            return 2
    if path is None:
        print("usage: python3 receipt_check.py PATH [--json]")
        return 2
    result = validate_file(path)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["verdict"] == "VALID" else 1


if __name__ == "__main__":
    sys.exit(main())
