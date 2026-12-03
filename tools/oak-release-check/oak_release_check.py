#!/usr/bin/env python3
"""Offline checker of a pinned OakAgentKit/oak release.

Reads a saved read of @oakagentkit/addon (key=value lines, e.g.
examples/saved_read.txt) and checks it against the pinned
OakAgentKit/oak commit. Stdlib only, no network, read-only:
it never fetches, publishes, or writes the saved read.

Saved-read format (one key=value per line, # comments allowed):
  package=@oakagentkit/addon
  repo=https://github.com/OakAgentKit/oak
  commit=edd889b3fdd0a0964533086d21d3e66d6801219b
  version=<non-empty>
  disclosure=<exact disclosure text, echoed verbatim>

Usage:
  python3 oak_release_check.py PATH [--expect-disclosure TEXT] [--json]
Exit codes: 0 MATCH, 1 MISMATCH or invalid read, 2 usage error.
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
EXPECTED_REPO = "https://github.com/OakAgentKit/oak"
EXPECTED_PACKAGE = "@oakagentkit/addon"
REQUIRED_KEYS = ("package", "repo", "commit", "version", "disclosure")


def parse_saved_read(text):
    """Parse key=value text into a dict; raises ValueError on dup/bad lines."""
    if not isinstance(text, str):
        raise ValueError("saved read must be text")
    data = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError("line %d: expected key=value" % lineno)
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if not key:
            raise ValueError("line %d: empty key" % lineno)
        if key in data:
            raise ValueError("line %d: duplicate key %r" % (lineno, key))
        data[key] = value
    return data


def _check(name, expected, actual):
    ok = actual == expected
    return {"name": name, "expected": expected, "actual": actual, "ok": ok}


def check_data(data, expected_disclosure=None):
    """Check a parsed dict; returns {verdict, checks, disclosure}."""
    checks = []
    for key in REQUIRED_KEYS:
        present = key in data and data[key] != ""
        checks.append({"name": "present:%s" % key, "expected": "present and non-empty",
                       "actual": data.get(key, "<missing>"), "ok": present})
    checks.append(_check("package", EXPECTED_PACKAGE, data.get("package", "<missing>")))
    checks.append(_check("repo", EXPECTED_REPO, data.get("repo", "<missing>")))
    checks.append(_check("commit", PINNED_COMMIT, data.get("commit", "<missing>")))
    if expected_disclosure is not None:
        checks.append(_check("disclosure_exact", expected_disclosure,
                             data.get("disclosure", "<missing>")))
    verdict = "MATCH" if all(c["ok"] for c in checks) else "MISMATCH"
    return {"verdict": verdict, "checks": checks,
            "disclosure": data.get("disclosure", ""),
            "package": data.get("package", ""), "repo": data.get("repo", ""),
            "commit": data.get("commit", ""), "version": data.get("version", "")}


def check_text(text, expected_disclosure=None):
    try:
        data = parse_saved_read(text)
    except ValueError as exc:
        return {"verdict": "MISMATCH", "checks": [{"name": "parse", "expected": "valid key=value",
                "actual": str(exc), "ok": False}], "disclosure": "",
                "package": "", "repo": "", "commit": "", "version": ""}
    return check_data(data, expected_disclosure)


def check_file(path, expected_disclosure=None):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return {"verdict": "MISMATCH", "checks": [{"name": "read", "expected": "readable file",
                "actual": "%s: %s" % (type(exc).__name__, exc), "ok": False}],
                "disclosure": "", "package": "", "repo": "", "commit": "", "version": ""}
    return check_text(text, expected_disclosure)


def format_result(result):
    lines = ["verdict: %s" % result["verdict"],
             "package: %s" % result["package"],
             "repo: %s" % result["repo"],
             "commit: %s" % result["commit"],
             "version: %s" % result["version"],
             "disclosure: %s" % result["disclosure"]]
    for c in result["checks"]:
        lines.append("%s: %s" % ("ok" if c["ok"] else "FAIL", c["name"]))
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    path, expected_disclosure, as_json = None, None, False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            as_json = True
            i += 1
        elif a == "--expect-disclosure" and i + 1 < len(args):
            expected_disclosure = args[i + 1]
            i += 2
        elif not a.startswith("-") and path is None:
            path = a
            i += 1
        else:
            print("usage: python3 oak_release_check.py PATH [--expect-disclosure TEXT] [--json]")
            return 2
    if path is None:
        print("usage: python3 oak_release_check.py PATH [--expect-disclosure TEXT] [--json]")
        return 2
    result = check_file(path, expected_disclosure)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["verdict"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
