#!/usr/bin/env python3
"""Offline Oak release checker (stdlib only).

Verifies a saved read (JSON) of @oakagentkit/addon
against a pinned OakAgentKit/oak commit.
Checks: repo, commit, commit URL, package name,
non-empty disclosure, and - when supplied - the
exact disclosure text from a file. No network.
With --check-provenance, also validates the
_provenance object (see README.md) and explicitly
flags disclosure UNKNOWN as disclosure_unknown.

Usage:
  python3 oak_release_check.py SAVED_READ.json
      [--expected-disclosure FILE] [--pinned-commit SHA]
      [--check-provenance] [--json]

Exit: 0 clean, 1 findings, 2 usage/unreadable input.
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
EXPECTED_REPO = "OakAgentKit/oak"
EXPECTED_PACKAGE = "@oakagentkit/addon"
USAGE = "usage: python3 oak_release_check.py SAVED_READ.json [--expected-disclosure FILE] [--pinned-commit SHA] [--check-provenance] [--json]"
PROVENANCE_FIELDS = ("repo", "commit", "url", "package", "disclosure")


def _finding(code, detail):
    return {"code": code, "detail": detail}


def check_provenance(data):
    """Validate _provenance in a saved-read dict.

    Returns a list of findings (empty when provenance is
    complete, matches the top-level fields, and the
    disclosure is not UNKNOWN). Disclosure UNKNOWN is
    always explicitly flagged as disclosure_unknown.
    """
    if not isinstance(data, dict):
        return [_finding("not_an_object", "saved read must be a JSON object")]
    findings = []
    if "_provenance" not in data:
        findings.append(_finding("missing_provenance", "missing field: _provenance"))
    elif not isinstance(data["_provenance"], dict):
        findings.append(_finding("bad_provenance", "field _provenance must be an object"))
    else:
        prov = data["_provenance"]
        for field in PROVENANCE_FIELDS:
            if field not in prov:
                findings.append(_finding("missing_provenance_field", "missing provenance entry: %s" % field))
                continue
            entry = prov[field]
            if not isinstance(entry, dict):
                findings.append(_finding("bad_provenance_field", "provenance entry %s must be an object" % field))
                continue
            for key in ("value", "source", "status"):
                if key not in entry:
                    findings.append(_finding("bad_provenance_field", "provenance entry %s missing: %s" % (field, key)))
                elif not isinstance(entry[key], str) or not entry[key]:
                    findings.append(_finding("bad_provenance_field", "provenance entry %s.%s must be a non-empty string" % (field, key)))
            if isinstance(entry.get("value"), str) and field in data and entry["value"] != data[field]:
                findings.append(_finding("provenance_mismatch", "provenance %s value %r does not match top-level %r" % (field, entry["value"], data[field])))
    # Explicitly flag UNKNOWN disclosure, from either source.
    unknown = data.get("disclosure") == "UNKNOWN"
    prov = data.get("_provenance")
    if isinstance(prov, dict):
        entry = prov.get("disclosure")
        if isinstance(entry, dict) and (entry.get("value") == "UNKNOWN" or entry.get("status") == "UNKNOWN"):
            unknown = True
    if unknown:
        findings.append(_finding("disclosure_unknown", "disclosure is UNKNOWN; exact disclosure text was not confirmed"))
    return findings


def check_saved_read(data, pinned_commit=PINNED_COMMIT, expected_disclosure=None, check_provenance_flag=False):
    if not isinstance(data, dict):
        return [_finding("not_an_object", "saved read must be a JSON object")]
    findings = []
    for field in ("repo", "commit", "url", "package", "disclosure"):
        if field not in data:
            findings.append(_finding("missing_field", "missing field: %s" % field))
        elif not isinstance(data[field], str) or not data[field]:
            findings.append(_finding("bad_field", "field %s must be a non-empty string" % field))
    if findings:
        return findings
    if data["repo"] != EXPECTED_REPO:
        findings.append(_finding("wrong_repo", "repo is %r, expected %r" % (data["repo"], EXPECTED_REPO)))
    if data["commit"] != pinned_commit:
        findings.append(_finding("wrong_commit", "commit is %r, pinned is %r" % (data["commit"], pinned_commit)))
    expected_url = "https://github.com/%s@%s" % (EXPECTED_REPO, pinned_commit)
    if data["url"] != expected_url:
        findings.append(_finding("wrong_url", "url is %r, expected %r" % (data["url"], expected_url)))
    if data["package"] != EXPECTED_PACKAGE:
        findings.append(_finding("wrong_package", "package is %r, expected %r" % (data["package"], EXPECTED_PACKAGE)))
    if expected_disclosure is not None and data["disclosure"] != expected_disclosure:
        findings.append(_finding("disclosure_mismatch", "disclosure does not exactly match --expected-disclosure text"))
    if check_provenance_flag:
        findings.extend(check_provenance(data))
    return findings


def check_file(path, pinned_commit=PINNED_COMMIT, expected_disclosure=None, check_provenance_flag=False):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return [_finding("unreadable", str(exc))]
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return [_finding("parse_error", "%s at line %s" % (exc.msg, exc.lineno))]
    return check_saved_read(data, pinned_commit, expected_disclosure, check_provenance_flag)


def _parse(args):
    if not args:
        return None
    path, expected, pinned, as_json, prov = args[0], None, PINNED_COMMIT, False, False
    i = 1
    while i < len(args):
        a = args[i]
        if a == "--json":
            if as_json:
                return None
            as_json = True
        elif a == "--check-provenance":
            if prov:
                return None
            prov = True
        elif a in ("--expected-disclosure", "--pinned-commit"):
            if i + 1 >= len(args):
                return None
            if a == "--expected-disclosure":
                if expected is not None:
                    return None
                expected = args[i + 1]
            else:
                pinned = args[i + 1]
            i += 1
        else:
            return None
        i += 1
    if not path or path.startswith("-"):
        return None
    return path, expected, pinned, as_json, prov


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse(args)
    if parsed is None:
        print(USAGE)
        return 2
    path, expected_path, pinned, as_json, prov = parsed
    expected = None
    if expected_path is not None:
        try:
            expected = Path(expected_path).read_text(encoding="utf-8")
        except OSError as exc:
            print("error: cannot read expected disclosure: %s" % exc)
            return 2
        if expected.endswith("\n"):
            expected = expected[:-1]
    findings = check_file(path, pinned, expected, prov)
    result = {"file": path, "pinned_commit": pinned, "ok": not findings, "findings": findings}
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        for f in findings:
            print("%s: %s: %s" % (path, f["code"], f["detail"]))
        print("%s: %s" % (path, "ok" if not findings else "%d finding(s)" % len(findings)))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
