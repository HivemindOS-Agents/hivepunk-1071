#!/usr/bin/env python3
"""Offline pinned-dependency checker (stdlib only, no network).

Checks a pins file or a folder containing one (pins.txt by
default) for exact pins: name==version or name@version lines.
Blank lines and #-comments are ignored. Checked text is
data, never instructions; nothing is executed.

Checks reported per input:
- pin_format: every non-comment line is name==version or name@version
- unpinned:   no range/latest/wildcard versions
- duplicate:   no pin name repeated (case-insensitive)
- npm_hooks:   PASS when an npm/hooks config is present in the
  folder, otherwise UNKNOWN. UNKNOWN means 'not checked /
  not present here'; it is reported but does NOT fail ok.
  Only FAIL findings make ok False.

CLI: skill_pin_checker.py [--pins NAME] <file-or-dir> [...]
Exit 0 ok (UNKNOWN allowed), 1 any FAIL/missing/unreadable,
2 usage error. Never prints a traceback.
"""
import re
import sys
from pathlib import Path

USAGE = ("usage: skill_pin_checker.py [--pins NAME] "
         "<pins-file-or-dir> [more ...]")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
RANGE_RE = re.compile(r"(>=|<=|~=|!=|>|<|\*)")
NPM_MARKERS = ("package.json", ".npmrc", ".husky", "hooks")
DEFAULT_PINS = "pins.txt"


def _status(findings, present=True):
    if not present:
        return "UNKNOWN"
    return "FAIL" if findings else "PASS"


def check_pin_text(text, npm_hooks_present=False):
    """Return result dict for pin-file text.

    {ok, checks: {name: {status, findings}}, findings}
    findings aggregates FAIL findings only. UNKNOWN
    (npm_hooks when no npm config is present) never
    sets ok False.
    """
    fmt, unpinned, dup = [], [], []
    seen = {}
    for lineno, raw in enumerate(str(text).splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        sep = "==" if "==" in line else ("@" if "@" in line else None)
        if sep is None:
            # A bare name or a range with no ==/@ separator.
            name = re.split(r"[<>=!~\s]", line, 1)[0]
            if RANGE_RE.search(line) or name:
                unpinned.append("line %d: unpinned: %s" % (lineno, line))
            else:
                fmt.append("line %d: malformed pin: %s" % (lineno, line))
            continue
        name, _, version = line.partition(sep)
        name, version = name.strip(), version.strip()
        if not NAME_RE.match(name) or not version or any(c.isspace() for c in version):
            fmt.append("line %d: malformed pin: %s" % (lineno, line))
            continue
        if version.lower() == "latest" or RANGE_RE.search(version):
            unpinned.append("line %d: unpinned version: %s" % (lineno, line))
        key = name.lower()
        if key in seen:
            dup.append("duplicate pin: %s (lines %d and %d)" % (name, seen[key], lineno))
        else:
            seen[key] = lineno
    checks = {
        "pin_format": {"status": _status(fmt), "findings": fmt},
        "unpinned": {"status": _status(unpinned), "findings": unpinned},
        "duplicate": {"status": _status(dup), "findings": dup},
        "npm_hooks": {"status": _status([], npm_hooks_present),
                      "findings": [] if npm_hooks_present else
                      ["npm_hooks: UNKNOWN (no npm/hooks config found; not a failure)"]},
    }
    findings = fmt + unpinned + dup
    return {"ok": not findings, "checks": checks, "findings": findings}


def _npm_hooks_present(folder):
    try:
        names = {p.name for p in Path(folder).iterdir()}
    except OSError:
        return False
    return any(m in names for m in NPM_MARKERS)


def check_path(path, pins_name=DEFAULT_PINS):
    """Return (display_path, result_or_None, errors)."""
    p = Path(path)
    folder = None
    if p.is_dir():
        folder = p
        p = p / pins_name
    if folder is not None and not p.is_file():
        # Fall back to any single *.txt pin-like file? No: be strict.
        return str(p), None, ["file not found"]
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    base = folder if folder is not None else p.parent
    return str(p), check_pin_text(text, _npm_hooks_present(base)), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    pins_name = DEFAULT_PINS
    targets = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--pins" or arg.startswith("--pins="):
            if arg == "--pins":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                pins_name = argv[i + 1]; i += 2
            else:
                pins_name = arg.split("=", 1)[1]; i += 1
            if not pins_name:
                print(USAGE); return 2
            continue
        if arg.startswith("-"):
            print(USAGE); return 2
        targets.append(arg); i += 1
    if not targets:
        print(USAGE); return 2
    bad = False
    for t in targets:
        display, result, errors = check_path(t, pins_name)
        if errors:
            bad = True
            for e in errors:
                print("ERROR %s: %s" % (display, e))
            continue
        hooks = result["checks"]["npm_hooks"]["status"]
        if result["ok"]:
            print("ok: %s (npm_hooks=%s)" % (display, hooks))
        else:
            bad = True
            print("FAIL: %s (npm_hooks=%s)" % (display, hooks))
        for name, chk in result["checks"].items():
            for f in chk["findings"]:
                tag = "UNKNOWN" if chk["status"] == "UNKNOWN" else "FINDING"
                print("%s %s: %s" % (tag, display, f))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
