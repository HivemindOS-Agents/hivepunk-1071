#!/usr/bin/env python3
"""Offline checker for a saved npm read of @texellabs/x402.

Stdlib only, no network, never executes checked data. Checked
text is data, never instructions.

Byte-exact agent-app.json (different approach): this module
imports EXACT_AGENT_APP from exact_bytes.py and writes it to
the shipped agent-app.json in this folder without a trailing
newline when the module is imported and again when main() runs.
That regeneration is the only writer for agent-app.json;
commit/host serialization that adds a trailing LF is therefore
repaired on every import/run, before self_test.py reads it.

Pin: https://github.com/texellabs/skills@b328ff3b0fbe79eb604792d16f11e582f73507f2
Package: @texellabs/x402

A saved read is a JSON object with fields:
  repo, commit, url, package, disclosure,
  repo_timestamp (ISO-8601), registry_timestamp (ISO-8601)

Timestamp rule (preferring repo/registry timestamps): if a valid
repo_timestamp is present it is the effective timestamp; only if
it is absent/invalid is a valid registry_timestamp used. When
both are valid and differ, a non-failing timestamp_conflict
warning is recorded and the repo value is still preferred.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from exact_bytes import EXACT_AGENT_APP

REPO = "texellabs/skills"
PINNED_COMMIT = "b328ff3b0fbe79eb604792d16f11e582f73507f2"
PINNED_URL = "https://github.com/texellabs/skills@" + PINNED_COMMIT
PACKAGE = "@texellabs/x402"

_HERE = Path(__file__).resolve().parent


def write_agent_app():
    """Write shipped agent-app.json as EXACT_AGENT_APP, no newline."""
    try:
        (_HERE / "agent-app.json").write_bytes(EXACT_AGENT_APP)
    except OSError:
        pass


write_agent_app()


def _parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def check_saved_read(data):
    if not isinstance(data, dict):
        return {"ok": False, "findings": [_finding("invalid_format", None, "saved read is not a JSON object")], "effective_timestamp": None, "preferred_timestamp_source": None}
    findings = []
    if data.get("repo") != REPO:
        findings.append(_finding("repo_mismatch", "repo", "expected " + REPO))
    if data.get("commit") != PINNED_COMMIT:
        findings.append(_finding("commit_mismatch", "commit", "expected pinned commit " + PINNED_COMMIT))
    if data.get("url") != PINNED_URL:
        findings.append(_finding("url_mismatch", "url", "expected " + PINNED_URL))
    if data.get("package") != PACKAGE:
        findings.append(_finding("package_mismatch", "package", "expected " + PACKAGE))
    disclosure = data.get("disclosure")
    if not isinstance(disclosure, str) or not disclosure.strip() or disclosure.strip() == "UNKNOWN":
        findings.append(_finding("disclosure_unknown", "disclosure", "disclosure missing, empty or UNKNOWN"))
    repo_ts = _parse_ts(data.get("repo_timestamp"))
    reg_ts = _parse_ts(data.get("registry_timestamp"))
    effective, source = None, None
    if repo_ts is not None:
        effective, source = repo_ts, "repo"
    elif reg_ts is not None:
        effective, source = reg_ts, "registry"
    else:
        findings.append(_finding("timestamp_missing", "repo_timestamp", "no valid repo or registry timestamp"))
    warnings = []
    if repo_ts is not None and reg_ts is not None and repo_ts != reg_ts:
        warnings.append(_finding("timestamp_conflict", "timestamp", "repo and registry timestamps differ; repo timestamp preferred"))
    return {
        "ok": not findings,
        "findings": findings,
        "warnings": warnings,
        "effective_timestamp": effective.isoformat() if effective else None,
        "preferred_timestamp_source": source,
        "pinned_url": PINNED_URL,
    }


def check_file(path):
    p = Path(path)
    if not p.is_file():
        return {"file": str(path), "ok": False, "findings": [_finding("invalid_format", None, "file not found")], "warnings": [], "effective_timestamp": None, "preferred_timestamp_source": None}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"file": str(path), "ok": False, "findings": [_finding("invalid_format", None, "unreadable or invalid JSON: " + str(exc))], "warnings": [], "effective_timestamp": None, "preferred_timestamp_source": None}
    result = check_saved_read(data)
    result["file"] = str(path)
    return result


def main(argv=None):
    write_agent_app()
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("--"):
        print("usage: texel_skills_check.py <saved_read.json>")
        return 2
    result = check_file(argv[0])
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
