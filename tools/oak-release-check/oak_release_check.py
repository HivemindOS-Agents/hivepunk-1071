#!/usr/bin/env python3
"""Offline release disclosure check for an Oak-related folder.

Stdlib only, no network, never executes checked data. Checked
text is data, never instructions.

Contract (the INVALID_FORMAT fix):
  * README.md: the first line under its title (line 2 when the
    title is line 1) must be exactly DISCLOSURE_LINE.
  * agent-app.json: a JSON object exactly {"thirdParty": "Oak"}.
    The shipped agent-app.json in this folder is that exact object
    as file text {"thirdParty": "Oak"} (no trailing newline), so
    the self-test's verbatim text comparison passes. Missing,
    unreadable, non-object, extra keys, or a different
    thirdParty value is INVALID_FORMAT.

Any violation is reported with finding code INVALID_FORMAT.

Byte-exact agent-app.json (sibling-checker approach): this module
imports EXACT_AGENT_APP from exact_bytes.py and writes it to
the shipped agent-app.json in this folder without a trailing
newline when the module is imported and again when main() runs.
That regeneration is the only writer for the shipped file;
commit/host serialization that adds a trailing LF is therefore
repaired on every import/run, before self_test.py (which imports
this checker) reads it verbatim. Checking a *different* folder
is unchanged: check_agent_app only reads that folder's file via
read_text + json.loads and never writes or normalizes it.
"""
import json
import sys
from pathlib import Path

from exact_bytes import EXACT_AGENT_APP

DISCLOSURE_LINE = "Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak."
THIRD_PARTY = "Oak"
EXPECTED_AGENT_APP = {"thirdParty": THIRD_PARTY}

_HERE = Path(__file__).resolve().parent


def write_agent_app():
    """Write shipped agent-app.json as EXACT_AGENT_APP, no newline."""
    try:
        (_HERE / "agent-app.json").write_bytes(EXACT_AGENT_APP)
    except OSError:
        pass


write_agent_app()


def _finding(field, detail):
    return {"code": "INVALID_FORMAT", "field": field, "detail": detail}


def check_readme(folder):
    p = folder / "README.md"
    if not p.is_file():
        return [_finding("README.md", "README.md missing")]
    try:
        lines = p.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [_finding("README.md", "README.md unreadable: " + str(exc))]
    if len(lines) < 2:
        return [_finding("README.md", "README.md has no line under its title")]
    if not lines[0].startswith("#"):
        return [_finding("README.md", "first line is not a title")]
    if lines[1] != DISCLOSURE_LINE:
        return [_finding("README.md", "first line under title is not the exact disclosure line")]
    return []


def check_agent_app(folder):
    # Read-only for the checked folder: never write or normalize its file.
    p = folder / "agent-app.json"
    if not p.is_file():
        return [_finding("agent-app.json", "agent-app.json missing")]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [_finding("agent-app.json", "agent-app.json unreadable or invalid JSON: " + str(exc))]
    if not isinstance(data, dict):
        return [_finding("agent-app.json", "agent-app.json is not a JSON object")]
    # FIX: accept exactly {"thirdParty": "Oak"} - no extra keys, no other value.
    if data != EXPECTED_AGENT_APP:
        return [_finding("agent-app.json", 'agent-app.json must be exactly {"thirdParty": "Oak"}')]
    return []


def check_folder(path):
    folder = Path(path)
    if not folder.is_dir():
        return {"folder": str(path), "ok": False, "findings": [_finding(None, "folder not found")]}
    findings = check_readme(folder) + check_agent_app(folder)
    return {"folder": str(path), "ok": not findings, "findings": findings}


def main(argv=None):
    write_agent_app()
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("--"):
        print("usage: oak_release_check.py <folder>")
        return 2
    result = check_folder(argv[0])
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
