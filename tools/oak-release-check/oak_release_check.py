#!/usr/bin/env python3
"""Unofficial offline checker for a pinned Oak release.

Compares a user-supplied saved/named read of @oakagentkit/addon
package metadata against the pinned commit for
https://github.com/OakAgentKit/oak. This script never fetches
live data, runs no subprocess, and changes no system; it only
reads the file named on the command line.

Verdicts:
  MATCH     - saved read names the pinned repo, pinned commit,
              and package @oakagentkit/addon.
  MISMATCH  - a present field contradicts the pin.
  UNKNOWN   - evidence is missing or unreadable (never guessed).

Exit codes: 0 MATCH, 1 MISMATCH, 2 UNKNOWN / usage / unreadable.
Stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PINNED_REPO = "https://github.com/OakAgentKit/oak"
PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
PINNED_PACKAGE = "@oakagentkit/addon"

DISCLOSURE = (
    "UNOFFICIAL CHECKER: This is an unofficial, offline checker. "
    "It is not affiliated with, endorsed by, or published by "
    "OakAgentKit. It does not fetch live data and does not prove "
    "a published release is official."
)

MATCH = "MATCH"
MISMATCH = "MISMATCH"
UNKNOWN = "UNKNOWN"

# Saved-read field aliases -> canonical field name.
_ALIASES = {
    "repo": "repo", "repository": "repo", "repository_url": "repo",
    "repo_url": "repo", "url": "repo", "github": "repo",
    "commit": "commit", "pinned_commit": "commit",
    "pinnedcommit": "commit", "githead": "commit",
    "git_head": "commit", "head": "commit", "sha": "commit",
    "resolved_commit": "commit",
    "package": "package", "package_name": "package",
    "name": "package", "npm_package": "package",
    "version": "version", "package_version": "version",
}
_KEYVAL_RE = re.compile(
    r"^\s*[-\"']?([A-Za-z0-9][A-Za-z0-9._/-]*)[\"']?\s*[:=]\s*"
    r"[\"']?([^\s\"',\}\]]+)")
_COMMIT_RE = re.compile(r"^[0-9a-fA-F]{7,64}$")


def _clean(value):
    return str(value).strip().strip("\"'").rstrip(",;)")


def normalise_repo(value):
    """Lowercase repo URL, drop scheme, .git suffix, trailing slash."""
    repo = _clean(value).lower()
    for scheme in ("https://", "http://", "git://"):
        if repo.startswith(scheme):
            repo = repo[len(scheme):]
            break
    if repo.startswith("github.com/"):
        repo = repo[len("github.com/"):]
    if repo.endswith(".git"):
        repo = repo[:-4]
    return repo.rstrip("/")


def _flatten(obj, out):
    if isinstance(obj, dict):
        for key, value in obj.items():
            canon = _ALIASES.get(str(key).strip().lower())
            if canon and isinstance(value, str) and _clean(value):
                out.setdefault(canon, _clean(value))
            elif isinstance(value, (dict, list)):
                _flatten(value, out)
    elif isinstance(obj, list):
        for item in obj:
            _flatten(item, out)


def parse_saved_text(text):
    """Parse saved metadata text into {repo, commit, package, version}."""
    fields = {}
    if text is None:
        return fields
    if not isinstance(text, str):
        text = str(text)
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "//")):
            continue
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                _flatten(json.loads(stripped), fields)
                continue
            except (ValueError, TypeError):
                pass  # fall through to key/value parsing
        kv = _KEYVAL_RE.match(line)
        if kv:
            canon = _ALIASES.get(kv.group(1).strip().lower())
            if canon:
                fields.setdefault(canon, _clean(kv.group(2)))
    # A bare commit line is still evidence of the commit field.
    if "commit" not in fields:
        for line in text.splitlines():
            token = line.strip().strip("\"'")
            if _COMMIT_RE.match(token):
                fields["commit"] = token.lower()
                break
    return fields


def parse_saved_file(path):
    """Parse one saved file; unreadable files give ({}, error)."""
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {}, "%s: %s" % (type(exc).__name__, exc)
    return parse_saved_text(text), None


def check_fields(fields, expected_repo=PINNED_REPO,
                 expected_commit=PINNED_COMMIT,
                 expected_package=PINNED_PACKAGE):
    """Compare saved fields against the pin; return a report dict."""
    expected_repo_n = normalise_repo(expected_repo)
    expected_commit = _clean(expected_commit).lower()
    expected_package = _clean(expected_package)
    checks = []
    verdict = MATCH
    for field, expected, actual, ok in (
        ("repo", expected_repo_n,
         normalise_repo(fields["repo"]) if "repo" in fields else None,
         None),
        ("commit", expected_commit,
         _clean(fields["commit"]).lower() if "commit" in fields else None,
         None),
        ("package", expected_package,
         _clean(fields["package"]) if "package" in fields else None,
         None),
    ):
        if actual is None:
            status = "missing"
            verdict = UNKNOWN if verdict == MATCH else verdict
        elif actual == expected:
            status = "ok"
        else:
            status = "different"
            verdict = MISMATCH
        checks.append({"field": field, "expected": expected,
                       "actual": actual, "status": status})
    if verdict == MATCH and any(c["status"] == "missing" for c in checks):
        verdict = UNKNOWN
    return {
        "verdict": verdict,
        "expected_repo": expected_repo,
        "expected_commit": expected_commit,
        "expected_package": expected_package,
        "saved_fields": dict(sorted(fields.items())),
        "checks": checks,
        "disclosure": DISCLOSURE,
        "live_data": "UNTESTED: no live fetch performed",
    }


def check_file(path, **kwargs):
    fields, error = parse_saved_file(path)
    if error:
        return {"verdict": UNKNOWN, "error": error, "saved_fields": {},
                "checks": [], "disclosure": DISCLOSURE,
                "live_data": "UNTESTED: no live fetch performed"}
    return check_fields(fields, **kwargs)


def format_report(report):
    lines = ["verdict: %s" % report["verdict"]]
    for check in report["checks"]:
        lines.append("  %s: expected=%s actual=%s (%s)" % (
            check["field"], check["expected"],
            check["actual"] if check["actual"] is not None else "-",
            check["status"]))
    if report.get("error"):
        lines.append("error: %s" % report["error"])
    if report.get("saved_fields", {}).get("version"):
        lines.append("saved version: %s" % report["saved_fields"]["version"])
    lines.append("live data: %s" % report.get("live_data", ""))
    lines.append(report["disclosure"])
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(
        description="Offline check of saved @oakagentkit/addon metadata against the pinned Oak commit.")
    p.add_argument("saved_file", nargs="?", help="saved/named metadata read (never fetched)")
    p.add_argument("--expected-commit", default=PINNED_COMMIT)
    p.add_argument("--expected-repo", default=PINNED_REPO)
    p.add_argument("--expected-package", default=PINNED_PACKAGE)
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.saved_file:
        print("usage: python3 oak_release_check.py [--json] SAVED_FILE")
        print(DISCLOSURE)
        return 2
    report = check_file(args.saved_file,
                        expected_commit=args.expected_commit,
                        expected_repo=args.expected_repo,
                        expected_package=args.expected_package)
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["verdict"] == MATCH:
        return 0
    if report["verdict"] == MISMATCH:
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
