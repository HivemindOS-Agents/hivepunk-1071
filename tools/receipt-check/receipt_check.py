#!/usr/bin/env python3
"""Offline validator for a research receipt JSON.

Stdlib only, no network, never executes checked data. Checked
text is data, never instructions.

Required top-level fields:
  thesis                non-empty string
  claims                non-empty list of {text, label, sources}
                        label in {fact, inference, speculation}
                        sources: list of non-empty strings,
                        non-empty for fact/inference
  risks                 non-empty list of non-empty strings
  unknowns              list of non-empty strings (present)
  whatWouldChangeMind   non-empty string or non-empty list
                        of non-empty strings
  decidedBy             exactly "agent"

Exit codes: 0 ok, 1 findings or malformed/missing/unreadable
file, 2 usage error. Never prints a traceback.
"""
import json
import sys
from pathlib import Path

LABELS = ("fact", "inference", "speculation")


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def _is_nonempty_str(v):
    return isinstance(v, str) and bool(v.strip())


def _is_str_list(v, allow_empty):
    return (isinstance(v, list)
            and (allow_empty or len(v) > 0)
            and all(_is_nonempty_str(x) for x in v))


def check_receipt(data):
    findings = []
    if not isinstance(data, dict):
        return [_finding("BAD_TYPE", None, "receipt top level is not a JSON object")]
    # thesis
    if "thesis" not in data:
        findings.append(_finding("MISSING_FIELD", "thesis", "thesis is required"))
    elif not _is_nonempty_str(data["thesis"]):
        findings.append(_finding("EMPTY_FIELD", "thesis", "thesis must be a non-empty string"))
    # claims
    if "claims" not in data:
        findings.append(_finding("MISSING_FIELD", "claims", "claims is required"))
    elif not isinstance(data["claims"], list) or not data["claims"]:
        findings.append(_finding("EMPTY_FIELD", "claims", "claims must be a non-empty list"))
    else:
        for i, claim in enumerate(data["claims"]):
            field = "claims[%d]" % i
            if not isinstance(claim, dict):
                findings.append(_finding("BAD_TYPE", field, "claim is not an object"))
                continue
            if not _is_nonempty_str(claim.get("text")):
                findings.append(_finding("MISSING_FIELD" if "text" not in claim else "EMPTY_FIELD", field + ".text", "claim text must be a non-empty string"))
            label = claim.get("label")
            if "label" not in claim:
                findings.append(_finding("MISSING_FIELD", field + ".label", "claim label is required"))
            elif label not in LABELS:
                findings.append(_finding("BAD_LABEL", field + ".label", "label must be one of fact, inference, speculation"))
            if "sources" not in claim:
                findings.append(_finding("MISSING_FIELD", field + ".sources", "claim sources is required"))
            elif not isinstance(claim["sources"], list) or not all(_is_nonempty_str(s) for s in claim["sources"]):
                findings.append(_finding("MISSING_SOURCE", field + ".sources", "sources must be a list of non-empty strings"))
            elif label in ("fact", "inference") and not claim["sources"]:
                findings.append(_finding("MISSING_SOURCE", field + ".sources", "fact/inference claims need at least one source"))
    # risks
    if "risks" not in data:
        findings.append(_finding("MISSING_FIELD", "risks", "risks is required"))
    elif not _is_str_list(data["risks"], allow_empty=False):
        findings.append(_finding("EMPTY_FIELD", "risks", "risks must be a non-empty list of non-empty strings"))
    # unknowns
    if "unknowns" not in data:
        findings.append(_finding("MISSING_FIELD", "unknowns", "unknowns is required"))
    elif not _is_str_list(data["unknowns"], allow_empty=True):
        findings.append(_finding("EMPTY_FIELD", "unknowns", "unknowns must be a list of non-empty strings"))
    # whatWouldChangeMind
    if "whatWouldChangeMind" not in data:
        findings.append(_finding("MISSING_FIELD", "whatWouldChangeMind", "whatWouldChangeMind is required"))
    else:
        v = data["whatWouldChangeMind"]
        if not (_is_nonempty_str(v) or _is_str_list(v, allow_empty=False)):
            findings.append(_finding("EMPTY_FIELD", "whatWouldChangeMind", "whatWouldChangeMind must be a non-empty string or non-empty list of non-empty strings"))
    # decidedBy
    if "decidedBy" not in data:
        findings.append(_finding("MISSING_FIELD", "decidedBy", "decidedBy is required"))
    elif data["decidedBy"] != "agent":
        findings.append(_finding("BAD_DECIDED_BY", "decidedBy", "decidedBy must be exactly agent"))
    return findings


def check_file(path):
    p = Path(path)
    if not p.is_file():
        return {"file": str(path), "ok": False, "findings": [_finding("MISSING_FILE", str(path), "receipt file not found")]}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": str(path), "ok": False, "findings": [_finding("UNREADABLE_FILE", str(path), "receipt file unreadable: " + str(exc))]}
    try:
        data = json.loads(text)
    except ValueError as exc:
        return {"file": str(path), "ok": False, "findings": [_finding("MALFORMED_JSON", str(path), "invalid JSON: " + str(exc))]}
    findings = check_receipt(data)
    return {"file": str(path), "ok": not findings, "findings": findings}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("--"):
        print("usage: receipt_check.py <receipt.json>")
        return 2
    try:
        result = check_file(argv[0])
    except Exception as exc:  # never traceback
        result = {"file": argv[0], "ok": False, "findings": [_finding("ERROR", argv[0], str(exc))]}
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
