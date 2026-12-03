#!/usr/bin/env python3
"""Offline checker for a pinned OakAgentKit/oak release.

Compares a saved read of @oakagentkit/addon against
exact disclosure text supplied by the caller.

Pinned commit: edd889b3fdd0a0964533086d21d3e66d6801219b
Expected package: @oakagentkit/addon

Saved read formats:
  - JSON file with fields: name, disclosure, and
    optionally version, license, commit, repository.
    Extra fields are ignored.
  - Plain-text file: the whole file content is the
    disclosure, verbatim (no stripping).

Exact comparison:
  - disclosure must equal the expected disclosure
    byte-for-byte as text (no normalisation, no
    stripping, no case folding).
  - name (JSON only) must equal @oakagentkit/addon.
  - commit (JSON only, when present) must equal the
    pinned commit (or --commit override).

The expected disclosure is NOT invented here: the
caller supplies it with --disclosure-file EXPECTED.txt
read verbatim. Without that flag the checker reports
missing_expected_disclosure and exits 1.

Stdlib only, no network, read-only. Exit:
0 = exact match, 1 = mismatch or unreadable input,
2 = usage error.

Usage: python3 oak_release_check.py PATH
       --disclosure-file EXPECTED.txt [--commit SHA] [--json]
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
EXPECTED_PACKAGE = "@oakagentkit/addon"


def _validate_commit(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("commit must be a non-empty string")
    return value


def load_saved_read(path):
    """Return {'format','name','disclosure','commit','raw'}.

    Raises ValueError on unreadable/invalid input.
    JSON is detected by a .json suffix or by leading '{'.
    """
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("%s: %s" % (type(exc).__name__, exc))
    stripped = text.lstrip()
    if p.suffix.lower() == ".json" or stripped.startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError("invalid JSON: %s" % exc)
        if not isinstance(data, dict):
            raise ValueError("saved read JSON must be an object")
        if "disclosure" not in data:
            raise ValueError("saved read JSON missing 'disclosure' field")
        if not isinstance(data["disclosure"], str):
            raise ValueError("'disclosure' must be a string")
        return {"format": "json",
                "name": data.get("name"),
                "disclosure": data["disclosure"],
                "commit": data.get("commit"),
                "version": data.get("version"),
                "license": data.get("license"),
                "raw": data}
    return {"format": "text", "name": None, "disclosure": text,
            "commit": None, "version": None, "license": None,
            "raw": text}


def load_expected_disclosure(path):
    """Read expected disclosure verbatim; ValueError if bad."""
    p = Path(path)
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("%s: %s" % (type(exc).__name__, exc))


def check_read(saved, expected_disclosure, expected_package=EXPECTED_PACKAGE,
               pinned_commit=PINNED_COMMIT):
    """Compare saved read dict against exact disclosure text.

    Returns {'ok','pinned_commit','expected_package',
    'format','findings'}; each finding is
    {'type','detail'}. Raises ValueError on bad input.
    """
    if not isinstance(expected_disclosure, str):
        raise ValueError("expected disclosure must be a string")
    if not isinstance(saved, dict) or not isinstance(saved.get("disclosure"), str):
        raise ValueError("saved read must be a dict with string 'disclosure'")
    pinned_commit = _validate_commit(pinned_commit)
    findings = []
    if saved.get("format") == "json":
        name = saved.get("name")
        if name is not None and name != expected_package:
            findings.append({"type": "name_mismatch",
                             "detail": "name %r != expected %r" % (name, expected_package)})
        commit = saved.get("commit")
        if commit is not None and commit != pinned_commit:
            findings.append({"type": "commit_mismatch",
                             "detail": "commit %r != pinned %r" % (commit, pinned_commit)})
    if saved["disclosure"] != expected_disclosure:
        findings.append({"type": "disclosure_mismatch",
                         "detail": "disclosure differs from expected text (saved %d chars, expected %d chars)" % (
                             len(saved["disclosure"]), len(expected_disclosure))})
    return {"ok": not findings, "pinned_commit": pinned_commit,
            "expected_package": expected_package,
            "format": saved.get("format"), "findings": findings,
            "finding_count": len(findings)}


def check_file(path, expected_disclosure, expected_package=EXPECTED_PACKAGE,
               pinned_commit=PINNED_COMMIT):
    """Load saved read and compare; adds 'file' and 'error'."""
    try:
        saved = load_saved_read(path)
    except ValueError as exc:
        return {"file": str(path), "error": str(exc), "ok": False,
                "pinned_commit": pinned_commit,
                "expected_package": expected_package,
                "format": None, "findings": [{"type": "unreadable", "detail": str(exc)}],
                "finding_count": 1}
    result = check_read(saved, expected_disclosure, expected_package, pinned_commit)
    result["file"] = str(path)
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        types = ", ".join(f.get("type", "?") for f in result.get("findings", []) if isinstance(f, dict))
        suffix = " (%s)" % types if types else ""
        return "%s: error: %s%s" % (result["file"], result["error"], suffix)
    if result["ok"]:
        return "%s: ok: %s matches pinned commit %s disclosure exactly" % (
            result["file"], result["expected_package"], result["pinned_commit"])
    lines = ["%s: %s: %s" % (result["file"], f["type"], f["detail"])
             for f in result["findings"]]
    lines.append("%s: mismatch (%d finding(s)) pinned: %s" % (
        result["file"], result["finding_count"], result["pinned_commit"]))
    return "\n".join(lines)


USAGE = ("usage: python3 oak_release_check.py PATH "
         "--disclosure-file EXPECTED.txt [--commit SHA] [--json]")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    disclosure_file, commit = None, PINNED_COMMIT
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            as_json = True
        elif a == "--disclosure-file":
            i += 1
            if i >= len(args):
                print(USAGE)
                return 2
            disclosure_file = args[i]
        elif a.startswith("--disclosure-file="):
            disclosure_file = a[len("--disclosure-file="):]
        elif a == "--commit":
            i += 1
            if i >= len(args):
                print(USAGE)
                return 2
            try:
                commit = _validate_commit(args[i])
            except ValueError:
                print(USAGE)
                return 2
        elif a.startswith("--commit="):
            try:
                commit = _validate_commit(a[len("--commit="):])
            except ValueError:
                print(USAGE)
                return 2
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print(USAGE)
            return 2
        i += 1
    if len(paths) != 1 or not disclosure_file:
        print(USAGE)
        return 2
    try:
        expected = load_expected_disclosure(disclosure_file)
    except ValueError as exc:
        result = {"file": paths[0],
                  "error": "expected disclosure: %s" % exc, "ok": False,
                  "pinned_commit": commit, "expected_package": EXPECTED_PACKAGE,
                  "format": None,
                  "findings": [{"type": "missing_expected_disclosure", "detail": str(exc)}],
                  "finding_count": 1}
        print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
        return 1
    result = check_file(paths[0], expected, pinned_commit=commit)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
