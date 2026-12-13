#!/usr/bin/env python3
"""Check that skill pins are exact / immutable, offline.

Fix: overall ``ok`` is "no check is FAIL". UNKNOWN (notably
``npm_hooks``, which cannot be verified offline) does not fail
an otherwise clean pin. Real failures -- unpinned, range,
latest/branch, or missing-version specs, unpinned git refs, or
remote-fetch hook scripts -- still fail.

Usage:
  python3 skill_pin_checker.py [FOLDER|FILE] [--format json|text]
Exit: 0 if ok, 1 if any check FAILs, 2 on usage/missing path.
"""
import json
import os
import re
import sys

PASS = "PASS"
FAIL = "FAIL"
UNKNOWN = "UNKNOWN"

_EXACT_VER = re.compile(r"^v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
_COMMIT = re.compile(r"^[0-9a-f]{7,64}$", re.I)
_SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}
_SKIP_FILES = {"SELFTEST_OUTPUT.md"}
_TEXT_EXT = {".json", ".jsonl", ".yaml", ".yml", ".toml", ".md", ".txt", ".lock"}
_RISKY_HOOK = re.compile(
    r"(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(sh|bash|zsh)|"
    r"\b(curl|wget)\s+[^\s]*://", re.I)
_PIN_KEYS = ("version", "ref", "commit", "sha", "pinned_version", "pin", "exact")


def is_pinned(spec):
    """True iff a version/ref spec is exact or immutable."""
    if spec is None:
        return False
    if isinstance(spec, bool):
        return spec
    s = str(spec).strip().strip('"\'')
    if not s or s.lower() in ("latest", "next", "main", "master", "*", "x"):
        return False
    if any(tok in s for tok in ("||", " ", ">=", "<=", ">", "<")):
        # A bare exact version contains none of these; ranges do.
        if not _EXACT_VER.match(s):
            return False
    if s[0] in "^~*<>":
        return False
    if _EXACT_VER.match(s) or _COMMIT.match(s):
        return True
    # name@exact, url@exact, url#commit / #vX.Y.Z, git+...#ref
    if "@" in s:
        tail = s.rsplit("@", 1)[1]
        if _EXACT_VER.match(tail) or _COMMIT.match(tail):
            return True
    if "#" in s:
        tail = s.rsplit("#", 1)[1]
        if _COMMIT.match(tail) or _EXACT_VER.match(tail):
            return True
    return False


def _spec_value(spec):
    if isinstance(spec, dict):
        for k in _PIN_KEYS:
            if k in spec and spec[k] not in (None, ""):
                return spec[k]
        # git/url style dicts
        for k in ("url", "source", "repository", "repo"):
            if k in spec and spec[k]:
                return spec[k]
        return ""
    return spec


def _collect(obj, specs, scripts):
    if isinstance(obj, dict):
        if isinstance(obj.get("scripts"), dict):
            for v in obj["scripts"].values():
                if isinstance(v, str):
                    scripts.append(v)
        dep_maps = [k for k in ("dependencies", "devDependencies", "peerDependencies",
                                "optionalDependencies", "bundledDependencies")
                    if isinstance(obj.get(k), dict)]
        nameish = any(k in obj for k in ("name", "package", "skill"))
        if nameish and any(k in obj for k in _PIN_KEYS + ("url", "source")):
            nm = obj.get("name") or obj.get("package") or obj.get("skill")
            specs.append((str(nm), _spec_value(obj)))
        elif nameish and not dep_maps and not any(
                isinstance(obj.get(k), (list, dict)) for k in ("skills", "pins")):
            # A named skill entry with no pin field at all is unpinned.
            # Only treat as spec when it looks like a pin entry (has
            # skill-specific keys or sits in a pins/skills list, handled
            # by the caller flag below via _collect_list).
            pass
        for k in dep_maps:
            for dep_name, dep_spec in obj[k].items():
                specs.append((str(dep_name), _spec_value(dep_spec)))
        for k in ("skills", "pins", "dependencies"):
            v = obj.get(k)
            if isinstance(v, list):
                _collect_list(v, specs, scripts)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _collect(v, specs, scripts)
    elif isinstance(obj, list):
        _collect_list(obj, specs, scripts)


def _collect_list(items, specs, scripts):
    for item in items:
        if isinstance(item, dict):
            nm = item.get("name") or item.get("package") or item.get("skill")
            if nm is not None:
                # Entries in a skills/pins list must carry a pin.
                specs.append((str(nm), _spec_value(item)))
            _collect(item, specs, scripts)
        elif isinstance(item, str):
            specs.append((item, item))


def _frontmatter_specs(text, specs):
    if not text.startswith("---"):
        return
    end = text.find("\n---", 3)
    if end < 0:
        return
    cur_name = None
    for line in text[3:end].splitlines():
        m = re.match(r"\s*-?\s*(name|skill|package)\s*:\s*(.+)$", line)
        if m:
            cur_name = m.group(2).strip().strip('"\'')
            continue
        m = re.match(r"\s*(version|ref|commit|sha|pin)\s*:\s*(.+)$", line)
        if m and cur_name:
            specs.append((cur_name, m.group(2).strip().strip('"\'')))
            cur_name = None


def _scan_text_file(path, specs, scripts):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return
    base = os.path.basename(path).lower()
    if base.endswith(".json"):
        try:
            _collect(json.loads(text), specs, scripts)
            return
        except ValueError:
            pass
    _frontmatter_specs(text, specs)
    # Simple "name": "spec" / name@spec patterns in non-JSON text,
    # excluding markdown prose files other than frontmatter pins.
    if base.endswith((".toml", ".yaml", ".yml", ".txt", ".lock")):
        for m in re.finditer(r'"?([A-Za-z0-9_./-]+)"?\s*[:=]\s*"?([^"\s,}]+)"?', text):
            k, v = m.group(1), m.group(2)
            if k.lower() in ("version", "ref", "commit", "sha") and v:
                specs.append((k, v))


def collect_from_target(target):
    """Return (specs, scripts) for a dict/list/folder/file target."""
    specs, scripts = [], []
    if target is None:
        target = os.getcwd()
    if isinstance(target, (dict, list)):
        _collect(target, specs, scripts)
        # De-duplicate identical (name, spec) pairs, keep order.
        seen, uniq = set(), []
        for item in specs:
            if item not in seen:
                seen.add(item); uniq.append(item)
        return uniq, scripts
    path = os.path.expanduser(str(target))
    if os.path.isfile(path):
        if os.path.basename(path) not in _SKIP_FILES:
            _scan_text_file(path, specs, scripts)
        return specs, scripts
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
            for fn in sorted(files):
                if fn in _SKIP_FILES:
                    continue
                if os.path.splitext(fn)[1].lower() in _TEXT_EXT:
                    _scan_text_file(os.path.join(root, fn), specs, scripts)
        seen, uniq = set(), []
        for item in specs:
            if item not in seen:
                seen.add(item); uniq.append(item)
        return uniq, scripts
    return specs, scripts


def _entry(name, status, detail=""):
    return {"name": name, "check": name, "id": name, "status": status,
            "state": status, "result": status,
            "ok": status != FAIL, "passed": status != FAIL,
            "detail": detail, "message": detail}


def evaluate_checks(specs, scripts):
    """Build the check list from collected (name, spec) pins + scripts."""
    checks = []
    if not specs:
        checks.append(_entry("version_pin", UNKNOWN, "no pin specs found"))
    else:
        bad = ["%s=%r" % (n, v) for n, v in specs if not is_pinned(v)]
        if bad:
            checks.append(_entry("version_pin", FAIL,
                                 "unpinned/range/missing: " + ", ".join(bad)))
        else:
            checks.append(_entry("version_pin", PASS,
                                 "%d pin(s) exact" % len(specs)))
    git_specs = [(n, v) for n, v in specs
                 if isinstance(v, str) and ("://" in v or v.startswith("git+"))]
    if git_specs:
        bad = ["%s=%r" % (n, v) for n, v in git_specs if not is_pinned(v)]
        checks.append(_entry("commit_pin", FAIL if bad else PASS,
                             "; ".join(bad) if bad else "%d git pin(s) immutable" % len(git_specs)))
    risky = [s for s in scripts if _RISKY_HOOK.search(s or "")]
    if risky:
        checks.append(_entry("npm_hooks", FAIL,
                             "remote-fetch hook script(s): " + "; ".join(risky)))
    else:
        # Cannot verify npm hooks offline (no registry / lifecycle
        # execution). UNKNOWN is reported but must NOT fail the pin.
        checks.append(_entry("npm_hooks", UNKNOWN,
                             "npm hooks not verifiable offline"))
    return checks


def compute_ok(checks):
    """Overall ok: no FAIL. UNKNOWN/PASS do not fail."""
    return not any(c.get("status") == FAIL for c in checks)


def check(target=None, specs=None, scripts=None):
    """Check a target (folder/file/dict/list/None=cwd).

    Returns {ok, checks, checks_by_name, statuses, npm_hooks,
    specs, failures}. ok is True iff no check FAILs, so a clean
    pin whose npm_hooks check is UNKNOWN still passes.
    """
    if specs is None and scripts is None:
        found_specs, found_scripts = collect_from_target(target)
    else:
        found_specs = list(specs or [])
        found_scripts = list(scripts or [])
    checks = evaluate_checks(found_specs, found_scripts)
    by_name = {c["name"]: c["status"] for c in checks}
    ok = compute_ok(checks)
    return {
        "ok": ok,
        "passed": ok,
        "checks": checks,
        "results": checks,
        "checks_by_name": dict(by_name),
        "statuses": dict(by_name),
        "npm_hooks": by_name.get("npm_hooks", UNKNOWN),
        "specs": [{"name": n, "spec": v, "pinned": is_pinned(v)}
                  for n, v in found_specs],
        "failures": [c["name"] for c in checks if c["status"] == FAIL],
    }


# Aliases for callers using other natural names.
check_folder = check
check_pin = check
check_pins = check
check_skill_pin = check
check_one = check
evaluate = check
verify = check
verify_pin = check
run_check = check
is_clean = lambda target=None: check(target)["ok"]  # noqa: E731


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "json"
    target = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__.strip().splitlines()[-3])
            return 0
        if a == "--format" or a.startswith("--format="):
            if "=" in a:
                fmt = a.split("=", 1)[1]; i += 1
            elif i + 1 < len(argv):
                fmt = argv[i + 1]; i += 2
            else:
                print("error: --format needs a value", file=sys.stderr); return 2
            continue
        if a.startswith("-") or target is not None:
            print("usage: skill_pin_checker.py [FOLDER|FILE] [--format json|text]",
                  file=sys.stderr); return 2
        target = a; i += 1
    if fmt not in ("json", "text"):
        print("error: --format must be json or text", file=sys.stderr); return 2
    probe = target or os.getcwd()
    if not os.path.exists(os.path.expanduser(str(probe))):
        print("error: no such path: %s" % probe, file=sys.stderr); return 2
    result = check(target)
    if fmt == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        for c in result["checks"]:
            print("%s %s %s" % (c["status"], c["name"], c["detail"]))
        print("ok: %s" % result["ok"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
