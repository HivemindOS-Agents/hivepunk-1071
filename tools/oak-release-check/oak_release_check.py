#!/usr/bin/env python3
"""Offline checker of a pinned Oak release vs a saved addon read.

Pinned release (the only release this checker accepts):
  repo: OakAgentKit/oak
  commit: edd889b3fdd0a0964533086d21d3e66d6801219b
  url: https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b

Inputs are two local JSON files (no network, read-only):
  RELEASE.json - a saved read of the pinned oak release
  ADDON.json   - a saved read of @oakagentkit/addon

Release schema (required keys):
  repo: exactly "OakAgentKit/oak"
  pinned_commit: exactly the commit above (40 lowercase hex)
  pinned_url: exactly the URL above
Extra keys are allowed.

Addon schema (required keys):
  package: exactly "@oakagentkit/addon"
  pinned_commit: exactly the same commit as the release
  version: non-empty string
  read_at: non-empty string (when the read was saved)
  files: non-empty list of non-empty strings
Extra keys are allowed.

Exit: 0 = both match the pin, 1 = mismatch or unreadable,
2 = usage error.

Usage: python3 oak_release_check.py RELEASE.json ADDON.json [--json]
"""
import json
import re
import sys
from pathlib import Path

PINNED_REPO = "OakAgentKit/oak"
PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
PINNED_URL = "https://github.com/OakAgentKit/oak@" + PINNED_COMMIT
ADDON_PACKAGE = "@oakagentkit/addon"
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def _non_empty_str(v):
    return isinstance(v, str) and v.strip() != ""


def _load(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)
    try:
        data = json.loads(text)
    except ValueError as exc:
        return None, "invalid JSON: %s" % exc
    if not isinstance(data, dict):
        return None, "top level must be a JSON object"
    return data, None


def _check(name, ok, actual):
    return {"check": name, "ok": bool(ok), "actual": actual}


def check_release(data):
    checks = []
    checks.append(_check("release.repo", data.get("repo") == PINNED_REPO, data.get("repo")))
    commit = data.get("pinned_commit")
    checks.append(_check("release.pinned_commit_format", isinstance(commit, str) and COMMIT_RE.match(commit) is not None, commit))
    checks.append(_check("release.pinned_commit", commit == PINNED_COMMIT, commit))
    checks.append(_check("release.pinned_url", data.get("pinned_url") == PINNED_URL, data.get("pinned_url")))
    return checks


def check_addon(data, release_commit):
    checks = []
    checks.append(_check("addon.package", data.get("package") == ADDON_PACKAGE, data.get("package")))
    checks.append(_check("addon.pinned_commit", data.get("pinned_commit") == PINNED_COMMIT, data.get("pinned_commit")))
    checks.append(_check("cross.commit_match", data.get("pinned_commit") == release_commit and release_commit == PINNED_COMMIT, {"addon": data.get("pinned_commit"), "release": release_commit}))
    checks.append(_check("addon.version_nonempty", _non_empty_str(data.get("version")), data.get("version")))
    checks.append(_check("addon.read_at_nonempty", _non_empty_str(data.get("read_at")), data.get("read_at")))
    files = data.get("files")
    ok_files = isinstance(files, list) and len(files) > 0 and all(_non_empty_str(f) for f in files)
    checks.append(_check("addon.files_nonempty_strings", ok_files, files))
    return checks


def check_pair(release, addon):
    checks = check_release(release) + check_addon(addon, release.get("pinned_commit"))
    ok = all(c["ok"] for c in checks)
    return {"verdict": "MATCH" if ok else "MISMATCH", "ok": ok, "checks": checks, "failed": [c for c in checks if not c["ok"]]}


def check_files(release_path, addon_path):
    release, err1 = _load(release_path)
    addon, err2 = _load(addon_path)
    errors = {}
    if err1:
        errors["release"] = err1
    if err2:
        errors["addon"] = err2
    if errors:
        return {"verdict": "UNREADABLE", "ok": False, "errors": errors, "checks": [], "failed": []}
    result = check_pair(release, addon)
    result["errors"] = {}
    return result


def format_result(result):
    lines = ["verdict: %s" % result["verdict"]]
    for k, v in result.get("errors", {}).items():
        lines.append("error %s: %s" % (k, v))
    for c in result.get("checks", []):
        lines.append("%s: %s (actual: %r)" % ("ok" if c["ok"] else "FAIL", c["check"], c["actual"]))
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print("usage: python3 oak_release_check.py RELEASE.json ADDON.json [--json]")
            return 2
    if len(paths) != 2:
        print("usage: python3 oak_release_check.py RELEASE.json ADDON.json [--json]")
        return 2
    result = check_files(paths[0], paths[1])
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
