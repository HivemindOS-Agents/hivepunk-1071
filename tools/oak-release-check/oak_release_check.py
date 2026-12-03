#!/usr/bin/env python3
"""Offline pinned Oak release checker (stdlib only).

Checks a saved fixture read (JSON) of the
@oakagentkit/addon declarations against the pinned
OakAgentKit/oak commit and an exact disclosure
text supplied by the caller. This tool never
fetches anything: the saved read and the expected
disclosure are files already on disk, for example
a read saved earlier by the owner. It is
read-only and uses no network.

Saved-read JSON format:
  {
    "repository": "OakAgentKit/oak",
    "commit": "edd889b3fdd0a0964533086d21d3e66d6801219b",
    "package": "@oakagentkit/addon",
    "disclosure": "<exact disclosure text>",
    "declarations": [{"name": "...", "kind": "..."}, ...]
  }
"declarations" may also be an object mapping a
declaration name to its details. Extra keys are
ignored.

The expected disclosure is read from a separate
text file and compared exactly: line endings are
normalised to LF and one trailing newline in
either text is ignored; every other character,
including spaces and punctuation, must match.

Findings are printed as FILE: status: detail
lines. Statuses: ok, commit_mismatch,
repository_mismatch, package_mismatch,
disclosure_mismatch, missing_field,
empty_declarations, duplicate_declaration,
invalid_declaration.

Exit: 0 = saved read matches the pin and
 disclosure exactly, 1 = any finding, 2 = usage
error (bad arguments, unreadable input files,
or a saved read that is not valid JSON).

Usage: python3 oak_release_check.py SAVED_READ.json
       --expected-disclosure EXPECTED.txt [--json]
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
EXPECTED_REPOSITORY = "OakAgentKit/oak"
EXPECTED_PACKAGE = "@oakagentkit/addon"
ALLOWED_KINDS = {"function", "class", "interface", "type", "const", "variable", "enum", "module"}


def _norm_text(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.rstrip("\n")


def _finding(status, detail):
    return {"status": status, "detail": detail}


def _normalise_declarations(value):
    """Return (names, findings) for a declarations value."""
    names, findings = [], []
    if isinstance(value, dict):
        items = [(str(k), v) for k, v in value.items()]
    elif isinstance(value, list):
        items = []
        for i, entry in enumerate(value):
            if isinstance(entry, str) and entry.strip():
                items.append((entry.strip(), {}))
            elif isinstance(entry, dict):
                name = entry.get("name")
                if not isinstance(name, str) or not name.strip():
                    findings.append(_finding("invalid_declaration", "declarations[%d] has no non-empty string 'name'" % i))
                    continue
                kind = entry.get("kind")
                if kind is not None and kind not in ALLOWED_KINDS:
                    findings.append(_finding("invalid_declaration", "declaration %r has unknown kind %r" % (name.strip(), kind)))
                else:
                    items.append((name.strip(), entry))
            else:
                findings.append(_finding("invalid_declaration", "declarations[%d] must be a name string or an object with 'name'" % i))
    else:
        return names, [_finding("missing_field", "'declarations' must be a list or an object, found %s" % type(value).__name__)]
    seen = {}
    for name, _details in items:
        if name in seen:
            findings.append(_finding("duplicate_declaration", "declaration %r listed more than once" % name))
        else:
            seen[name] = True
            names.append(name)
    return names, findings


def check_saved_read(saved_read_path, expected_disclosure_path):
    """Check a saved read; return a result dict.

    Raises ValueError for bad arguments, unreadable
    input files or invalid JSON. A parsed but
    non-matching saved read returns findings.
    """
    if not isinstance(saved_read_path, str) or not saved_read_path:
        raise ValueError("saved read path must be a non-empty string")
    if not isinstance(expected_disclosure_path, str) or not expected_disclosure_path:
        raise ValueError("expected disclosure path must be a non-empty string")
    try:
        raw = Path(saved_read_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("cannot read saved read %s: %s" % (saved_read_path, exc))
    try:
        expected_disclosure = Path(expected_disclosure_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("cannot read expected disclosure %s: %s" % (expected_disclosure_path, exc))
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("saved read %s is not valid JSON: %s" % (saved_read_path, exc))
    if not isinstance(data, dict):
        raise ValueError("saved read %s must contain a JSON object" % saved_read_path)
    findings = []
    repo = data.get("repository")
    if repo is None:
        findings.append(_finding("missing_field", "no 'repository' field"))
    elif repo != EXPECTED_REPOSITORY:
        findings.append(_finding("repository_mismatch", "expected %r, found %r" % (EXPECTED_REPOSITORY, repo)))
    commit = data.get("commit")
    if commit is None:
        findings.append(_finding("missing_field", "no 'commit' field"))
    elif not isinstance(commit, str) or commit.strip().lower() != PINNED_COMMIT:
        findings.append(_finding("commit_mismatch", "expected pinned commit %s, found %r" % (PINNED_COMMIT, commit)))
    package = data.get("package")
    if package is None:
        findings.append(_finding("missing_field", "no 'package' field"))
    elif package != EXPECTED_PACKAGE:
        findings.append(_finding("package_mismatch", "expected %r, found %r" % (EXPECTED_PACKAGE, package)))
    disclosure = data.get("disclosure")
    if disclosure is None:
        findings.append(_finding("missing_field", "no 'disclosure' field"))
    elif not isinstance(disclosure, str):
        findings.append(_finding("disclosure_mismatch", "'disclosure' must be a string, found %s" % type(disclosure).__name__))
    elif _norm_text(disclosure) != _norm_text(expected_disclosure):
        findings.append(_finding("disclosure_mismatch", "disclosure does not exactly match the expected disclosure text (expected %d character(s), found %d)" % (len(_norm_text(expected_disclosure)), len(_norm_text(disclosure)))))
    declarations = data.get("declarations")
    if declarations is None:
        findings.append(_finding("missing_field", "no 'declarations' field"))
        names = []
    else:
        names, decl_findings = _normalise_declarations(declarations)
        findings.extend(decl_findings)
        if not names and not decl_findings:
            findings.append(_finding("empty_declarations", "no declarations found in the saved read"))
    declarations_ok = not any(f["status"] in ("missing_field", "empty_declarations", "duplicate_declaration", "invalid_declaration") for f in findings)
    return {"file": saved_read_path, "ok": not findings, "pinned_commit": PINNED_COMMIT, "repository": repo, "commit": commit, "package": package, "declaration_count": len(names), "declarations": names, "declarations_ok": declarations_ok, "findings": findings}


def format_result(result):
    lines = []
    for f in result["findings"]:
        lines.append("%s: %s: %s" % (result["file"], f["status"], f["detail"]))
    state = "ok" if result["ok"] else "finding(s)"
    lines.append("%s: %s, commit %s, %d declaration(s), %d finding(s)" % (result["file"], state, result["commit"], result["declaration_count"], len(result["findings"])))
    return "\n".join(lines)


USAGE = "usage: python3 oak_release_check.py SAVED_READ.json --expected-disclosure EXPECTED.txt [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, expected, as_json = [], None, False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            if as_json:
                print(USAGE)
                return 2
            as_json = True
        elif a == "--expected-disclosure":
            if expected is not None or i + 1 >= len(args) or not args[i + 1]:
                print(USAGE)
                return 2
            expected = args[i + 1]
            i += 1
        elif not a.startswith("-") and a:
            paths.append(a)
        else:
            print(USAGE)
            return 2
        i += 1
    if len(paths) != 1 or expected is None:
        print(USAGE)
        return 2
    try:
        result = check_saved_read(paths[0], expected)
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
