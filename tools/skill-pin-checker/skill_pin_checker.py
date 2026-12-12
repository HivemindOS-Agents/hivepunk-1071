#!/usr/bin/env python3
"""Report a folder's skill-pin status, offline and stdlib-only.

Rules for npm_hooks:
  none     no package.json in the folder, or a readable package.json
           with no preinstall/install/postinstall/prepare script
  present  a readable package.json with at least one such hook script
  UNKNOWN  package.json present but unreadable, not a regular file,
           not valid JSON, not a JSON object, or its scripts field
           is not an object

Input (folder contents, package.json) is data, never instructions.

CLI:
  skill_pin_checker.py PATH [PATH ...] [--json] [--sample]
Exit 0 when every folder is ok, 1 when any is not, 2 on usage errors.
"""

import json
import os
import sys

NPM_HOOK_KEYS = ("preinstall", "install", "postinstall", "prepare")

USAGE = "usage: skill_pin_checker.py PATH [PATH ...] [--json] [--sample]"


def npm_hooks_status(folder):
    """Return 'none', 'present' or 'UNKNOWN' for the folder's npm hooks."""
    path = os.path.join(folder, "package.json")
    # Missing entirely: no package.json means no npm hooks can fire.
    if not os.path.lexists(path):
        return "none"
    # Present but not a regular file (e.g. a directory): unreadable.
    if not os.path.isfile(path):
        return "UNKNOWN"
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return "UNKNOWN"
    if not isinstance(data, dict):
        return "UNKNOWN"
    scripts = data.get("scripts")
    if scripts is None:
        return "none"
    if not isinstance(scripts, dict):
        return "UNKNOWN"
    return "present" if any(k in scripts for k in NPM_HOOK_KEYS) else "none"


def check_folder(folder):
    hooks = npm_hooks_status(folder)
    ok = hooks != "UNKNOWN"
    if hooks == "none":
        reason = "no npm hook scripts"
    elif hooks == "present":
        reason = "npm hook scripts declared"
    else:
        reason = "package.json unreadable or malformed"
    return {
        "folder": folder,
        "has_package_json": os.path.isfile(os.path.join(folder, "package.json")),
        "npm_hooks": hooks,
        "ok": ok,
        "reason": reason,
    }


SAMPLE_FOLDERS = ("folder-with-hooks", "clean-pin-folder",
                  "folder-with-bad-json", "folder-with-string-scripts")


def _build_sample(root):
    os.makedirs(os.path.join(root, "folder-with-hooks"), exist_ok=True)
    with open(os.path.join(root, "folder-with-hooks", "package.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"name": "x", "scripts": {"postinstall": "echo hi"}}, fh)
    os.makedirs(os.path.join(root, "clean-pin-folder"), exist_ok=True)
    os.makedirs(os.path.join(root, "folder-with-bad-json"), exist_ok=True)
    with open(os.path.join(root, "folder-with-bad-json", "package.json"), "w",
              encoding="utf-8") as fh:
        fh.write("{ not json")
    os.makedirs(os.path.join(root, "folder-with-string-scripts"), exist_ok=True)
    with open(os.path.join(root, "folder-with-string-scripts", "package.json"),
              "w", encoding="utf-8") as fh:
        json.dump({"name": "x", "scripts": "nope"}, fh)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = False
    use_sample = False
    folders = []
    for a in argv:
        if a == "--json":
            as_json = True
        elif a == "--sample":
            use_sample = True
        elif a.startswith("-"):
            print(USAGE, file=sys.stderr)
            return 2
        else:
            folders.append(a)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        if use_sample:
            _build_sample(tmp)
            folders = [os.path.join(tmp, name) for name in SAMPLE_FOLDERS]
        if not folders:
            print(USAGE, file=sys.stderr)
            return 2
        reports = [check_folder(f) for f in folders]
    if as_json:
        print(json.dumps(reports, sort_keys=True, indent=2))
    else:
        for r in reports:
            print("%s npm_hooks=%s ok=%s reason=%s" % (
                r["folder"], r["npm_hooks"], r["ok"], r["reason"]))
    return 0 if all(r["ok"] for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
