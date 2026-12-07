#!/usr/bin/env python3
"""Offline checker for research receipt JSON files.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

A valid receipt is a JSON object at
research/<YYYY-MM-DD>-<slug>.json (parent folder exactly
"research") with a non-empty "claims" list. Each claim
is an object with a non-empty "text" and a "label" in
LABELS (verified, unverified, disputed).

With --summary the CLI also prints total_claims and a
count per claim label, including zeroes, for ok and
bad receipts alike. Counts cover claims carrying a
valid label; total_claims counts every entry when
"claims" is a list, else 0.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

LABELS = ("verified", "unverified", "disputed")
FILENAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.json$")
USAGE = "usage: receipt_check.py [--summary] <receipt.json>"


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def check_filename(path):
    """Return a FILENAME finding or None.

    Requires parent folder exactly "research" and a
    <YYYY-MM-DD>-<slug>.json name with a real date, so
    deeper nesting (research/sub/...) and paths with
    no research/ segment fail, while research/... passes.
    """
    p = Path(path)
    if p.parent.name != "research":
        return _finding("FILENAME", str(path),
                        "receipt must sit directly in a research/ folder")
    m = FILENAME_RE.match(p.name)
    if not m:
        return _finding("FILENAME", p.name,
                        "name must be <YYYY-MM-DD>-<slug>.json")
    try:
        date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return _finding("FILENAME", p.name, "date in name is not a real date")
    return None


def summarize_claims(data):
    """Counts by claim label plus total claims.

    Total counts every entry when data["claims"] is a
    list, else 0. By-label counts only claims that are
    objects with a label in LABELS; every label appears,
    with 0 when absent, in LABELS order.
    """
    by_label = {label: 0 for label in LABELS}
    total = 0
    if isinstance(data, dict) and isinstance(data.get("claims"), list):
        claims = data["claims"]
        total = len(claims)
        for claim in claims:
            if isinstance(claim, dict) and claim.get("label") in by_label:
                by_label[claim["label"]] += 1
    return {"total_claims": total, "by_label": by_label}


def check_data(data):
    findings = []
    summary = summarize_claims(data)
    if not isinstance(data, dict):
        findings.append(_finding("BAD_TYPE", None,
                                 "receipt must be a JSON object"))
        return summary, findings
    claims = data.get("claims")
    if claims is None:
        findings.append(_finding("MISSING_CLAIMS", "claims",
                                 "claims list is required"))
    elif not isinstance(claims, list):
        findings.append(_finding("BAD_TYPE", "claims",
                                 "claims must be a list"))
    elif not claims:
        findings.append(_finding("EMPTY_CLAIMS", "claims",
                                 "claims list must not be empty"))
    else:
        for i, claim in enumerate(claims):
            field = "claims[%d]" % i
            if not isinstance(claim, dict):
                findings.append(_finding("BAD_CLAIM", field,
                                         "claim must be an object"))
                continue
            if not str(claim.get("text", "")).strip():
                findings.append(_finding("BAD_CLAIM", field + ".text",
                                         "claim text is required"))
            if claim.get("label") not in LABELS:
                findings.append(_finding("BAD_LABEL", field + ".label",
                                         "label must be one of: " + ", ".join(LABELS)))
    return summary, findings


def check_file(path):
    findings = []
    name_finding = check_filename(path)
    if name_finding:
        findings.append(name_finding)
    p = Path(path)
    if not p.is_file():
        findings.append(_finding("MISSING_FILE", str(path),
                                 "receipt file not found"))
        return {"file": str(path), "ok": False,
                "summary": summarize_claims(None), "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(_finding("UNREADABLE_FILE", str(path),
                                 "file unreadable: " + str(exc)))
        return {"file": str(path), "ok": False,
                "summary": summarize_claims(None), "findings": findings}
    try:
        data = json.loads(text)
    except ValueError as exc:
        findings.append(_finding("BAD_JSON", str(path),
                                 "invalid JSON: " + str(exc)))
        return {"file": str(path), "ok": False,
                "summary": summarize_claims(None), "findings": findings}
    summary, data_findings = check_data(data)
    findings.extend(data_findings)
    return {"file": str(path), "ok": not findings,
            "summary": summary, "findings": findings}


def format_summary(summary):
    lines = ["total_claims: %d" % summary["total_claims"]]
    for label in LABELS:
        lines.append("%s: %d" % (label, summary["by_label"][label]))
    return lines


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    summary_flag = False
    args = []
    for arg in argv:
        if arg == "--summary":
            if summary_flag:
                print(USAGE)
                return 2
            summary_flag = True
        elif arg.startswith("-"):
            print(USAGE)
            return 2
        else:
            args.append(arg)
    if len(args) != 1:
        print(USAGE)
        return 2
    path = args[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        result = {"file": path, "ok": False,
                  "summary": summarize_claims(None),
                  "findings": [_finding("ERROR", path, str(exc))]}
    print(json.dumps(result, indent=2, sort_keys=True))
    if summary_flag:
        for line in format_summary(result["summary"]):
            print(line)
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
