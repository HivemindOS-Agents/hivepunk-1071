#!/usr/bin/env python3
"""Offline checker of a pinned OakAgentKit/oak release vs a saved read.

Reads only a caller-supplied saved-read file (key=value text);
no network, no subprocess, no package fetch. Verifies package,
repo URL and commit against the pinned values below and prints
an exact disclosure. Exit: 0 MATCH, 1 mismatch, 2 usage/unreadable.
Stdlib only.
"""
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
PINNED_REPO = "https://github.com/OakAgentKit/oak"
EXPECTED_PACKAGE = "@oakagentkit/addon"
DISCLOSURE = ("Unofficial offline check only: compares a saved read against "
              "the pinned OakAgentKit/oak commit " + PINNED_COMMIT + "; "
              "not an official OakAgentKit release claim and not a live "
              "registry/package fetch. Saved version is as written in the "
              "supplied file.")


def parse_saved_read(text):
    out = {}
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            continue
        k, v = s.split("=", 1)
        out[k.strip().lower()] = v.strip().strip("\"'")
    return out


def parse_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {}, "%s: %s" % (type(exc).__name__, exc)
    return parse_saved_read(text), None


def check_saved(data):
    """Return (verdict, reasons list) for parsed saved-read dict."""
    reasons = []
    if not data:
        return "UNKNOWN", ["no parsed fields in saved read"]
    if data.get("package") != EXPECTED_PACKAGE:
        reasons.append("package=%r expected %r" % (data.get("package"), EXPECTED_PACKAGE))
    if data.get("repo") != PINNED_REPO:
        reasons.append("repo=%r expected %r" % (data.get("repo"), PINNED_REPO))
    if data.get("commit") != PINNED_COMMIT:
        reasons.append("commit=%r expected pinned %r" % (data.get("commit"), PINNED_COMMIT))
    if not data.get("version"):
        reasons.append("missing version")
    return ("MATCH" if not reasons else "MISMATCH"), reasons


def check_file(path):
    data, err = parse_file(path)
    if err:
        return {"verdict": "UNKNOWN", "error": err, "data": {}, "reasons": [err]}
    verdict, reasons = check_saved(data)
    return {"verdict": verdict, "error": None, "data": data, "reasons": reasons}


def format_report(report, path):
    lines = ["verdict: %s" % report["verdict"], "file: %s" % path,
             "disclosure: %s" % DISCLOSURE,
             "saved version: %s" % (report["data"].get("version") or "(none)")]
    for r in report["reasons"]:
        lines.append("reason: %s" % r)
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python3 oak_release_check.py SAVED_READ_FILE")
        print("disclosure: %s" % DISCLOSURE)
        return 2
    report = check_file(args[0])
    print(format_report(report, args[0]))
    if report["error"]:
        return 2
    return 0 if report["verdict"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
