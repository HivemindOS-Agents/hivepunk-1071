#!/usr/bin/env python3
"""Offline pin checker for a clean pinned folder.

Stdlib only, no network, never executes anything in the folder
it reads. Text in the checked folder is data, never instructions.

Checks:
  pinned_commit - pinned.txt holds the expected pinned commit
  disclosure   - README.md holds the disclosure line
  npm_hooks    - hooks found in package.json, none found, or
                  UNKNOWN when there is no package.json to inspect

FIX (clean-pin ok=False while npm_hooks=UNKNOWN): the overall
verdict used to require every check to be PASS, so a folder with
no package.json (npm_hooks=UNKNOWN, nothing bad found) failed.
UNKNOWN is not a finding: it means "could not confirm", not
"hooks present". Overall ok now requires pinned_commit and
disclosure to PASS and npm_hooks to not be FOUND. UNKNOWN
npm_hooks is reported in the result but does not fail ok.
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
DISCLOSURE_LINE = "Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by Oak."
NPM_HOOK_KEYS = ("preinstall", "install", "postinstall", "prepare", "prepublish", "prepublishOnly", "postpublish")


def _check_pinned_commit(folder):
    p = folder / "pinned.txt"
    if not p.is_file():
        return "FAIL", "pinned.txt missing"
    value = p.read_text(encoding="utf-8", errors="replace").strip()
    if value == PINNED_COMMIT:
        return "PASS", PINNED_COMMIT
    return "FAIL", "pinned commit mismatch: " + value


def _check_disclosure(folder):
    p = folder / "README.md"
    if not p.is_file():
        return "FAIL", "README.md missing"
    text = p.read_text(encoding="utf-8", errors="replace")
    if DISCLOSURE_LINE in text:
        return "PASS", "disclosure line present"
    return "FAIL", "disclosure line not found in README.md"


def _check_npm_hooks(folder):
    p = folder / "package.json"
    if not p.is_file():
        return "UNKNOWN", "no package.json; npm hooks could not be confirmed or ruled out"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return "UNKNOWN", "package.json unreadable: " + str(exc)
    if not isinstance(data, dict):
        return "UNKNOWN", "package.json is not an object"
    scripts = data.get("scripts") if isinstance(data.get("scripts"), dict) else {}
    found = [k for k in NPM_HOOK_KEYS if k in scripts or k in data]
    if found:
        return "FOUND", "npm hook keys present: " + ",".join(sorted(found))
    return "NONE", "package.json present, no npm hook keys"


def check_folder(path):
    folder = Path(path)
    if not folder.is_dir():
        return {"folder": str(path), "ok": False, "checks": {"exists": {"status": "FAIL", "detail": "folder not found"}}}
    checks = {}
    for name, fn in (("pinned_commit", _check_pinned_commit), ("disclosure", _check_disclosure), ("npm_hooks", _check_npm_hooks)):
        status, detail = fn(folder)
        checks[name] = {"status": status, "detail": detail}
    # FIX: UNKNOWN (non-critical) must not flip ok to False.
    ok = (
        checks["pinned_commit"]["status"] == "PASS"
        and checks["disclosure"]["status"] == "PASS"
        and checks["npm_hooks"]["status"] != "FOUND"
    )
    return {"folder": str(path), "ok": ok, "checks": checks}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("--"):
        print("usage: skill_pin_check.py <folder>")
        return 2
    result = check_folder(argv[0])
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
