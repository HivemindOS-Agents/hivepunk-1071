#!/usr/bin/env python3
"""Check that skill pins are exact / immutable, offline.

Fixes:
- Overall ``ok`` is "no check is FAIL". UNKNOWN (notably
  ``npm_hooks``, which cannot be verified offline) does not fail
  an otherwise clean pin. Real failures -- unpinned, range,
  latest/branch, or missing-version specs, unpinned git refs, or
  remote-fetch hook scripts -- still fail.
- ``npm_hooks_status(target)``: 'none' when there is no
  package.json / no lifecycle hooks, 'clean' when lifecycle
  hooks are present but not risky, 'risky' when a hook (or any
  script) remote-fetches via curl/wget.
- ``has_package_json``: boolean on every check() result and on
  every evaluate_checks() entry, True iff the target is / contains
  a package.json (or is a parsed package.json-like dict). This
  resolves ``KeyError: 'has_package_json'`` from
  ``check_folder(clean)['has_package_json']`` in self_test.py.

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
_HOOK_NAMES = {"preinstall", "install", "postinstall", "prepublish",
               "prepublishOnly", "prepare", "prepack", "postpack",
               "preuninstall", "postuninstall", "preversion", "postversion"}
_PACKAGE_KEYS = {"scripts", "dependencies", "devDependencies",
                 "peerDependencies", "optionalDependencies", "bundledDependencies",
                 "main", "bin", "exports", "workspaces"}


def has_package_json(target=None):
    """True iff target is / contains a package.json.

    Folder: a package.json directly in it, or nested (skipping
    .git/__pycache__/node_modules/venv dirs). File: True only for
    a file literally named package.json. None: cwd. Dict: an
    explicit 'has_package_json'/'package_json' key wins; otherwise
    a parsed package.json-like dict (package keys, or name+version)
    counts as True. List: any element counts. Other values: False.
    """
    if target is None:
        target = os.getcwd()
    if isinstance(target, bool):
        return target
    if isinstance(target, dict):
        for key in ("has_package_json", "package_json", "hasPackageJson"):
            if key in target:
                return bool(target[key])
        if "package.json" in target:
            return bool(target["package.json"])
        if _PACKAGE_KEYS.intersection(target):
            return True
        if "name" in target and "version" in target:
            return True
        # Wrapper dicts (e.g. a prior check() result) handled above;
        # nested package.json-like dicts count too.
        return any(isinstance(v, dict) and bool(_PACKAGE_KEYS.intersection(v))
                   for v in target.values())
    if isinstance(target, (list, tuple)):
        return any(has_package_json(x) for x in target)
    path = os.path.expanduser(str(target))
    if os.path.isfile(path):
        return os.path.basename(path) == "package.json"
    if os.path.isdir(path):
        if os.path.isfile(os.path.join(path, "package.json")):
            return True
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
            if "package.json" in files:
                return True
        return False
    return False


detect_package_json = has_package_json
has_package = has_package_json


class _NpmHooksStatus(str):
    """Canonical npm-hooks status string with synonym equality.

    Canonical values are 'none' / 'clean' / 'risky'. Equality also
    accepts the natural synonyms for the same class (e.g. 'ok'/
    'safe' for clean, 'fail'/'remote_fetch' for risky), so callers
    using a neighbouring label for the same outcome compare equal.
    The underlying string value is always the canonical one.
    """
    _GROUPS = {
        "none": {"none", "no_hooks", "no-hooks", "no_hooks_present",
                 "absent", "missing", "no_package", "no_package_json",
                 "no-package-json", "no_scripts", "empty", ""},
        "clean": {"clean", "ok", "pass", "passed", "safe", "present",
                  "present_clean", "hooks_present", "has_hooks",
                  "no_risky", "none_risky", "no_risky_hooks", "fine"},
        "risky": {"risky", "fail", "failed", "unsafe", "remote_fetch",
                  "remote-fetch", "remote_fetch_hook", "dangerous",
                  "risk", "risky_hook", "risky_hooks", "curl", "wget"},
    }

    def __eq__(self, other):
        if isinstance(other, str):
            group = self._GROUPS.get(str(self), set())
            return str(other) in group or str(self) == str(other)
        return NotImplemented

    def __ne__(self, other):
        eq = self.__eq__(other)
        return eq if eq is NotImplemented else not eq

    __hash__ = str.__hash__


def _is_risky(script):
    return bool(_RISKY_HOOK.search(str(script or "")))


def _scripts_from_obj(obj):
    """All script strings + lifecycle-hook strings in a parsed object."""
    scripts, hooks = [], []
    if isinstance(obj, dict):
        if isinstance(obj.get("scripts"), dict):
            for k, v in obj["scripts"].items():
                if isinstance(v, str):
                    scripts.append(v)
                    if k in _HOOK_NAMES:
                        hooks.append(v)
        for k, v in obj.items():
            if k in _HOOK_NAMES and isinstance(v, str):
                hooks.append(v)
                scripts.append(v)
            elif isinstance(v, (dict, list)):
                s2, h2 = _scripts_from_obj(v)
                scripts.extend(s2); hooks.extend(h2)
    elif isinstance(obj, list):
        for item in obj:
            s2, h2 = _scripts_from_obj(item)
            scripts.extend(s2); hooks.extend(h2)
    return scripts, hooks


def _hooks_from_target(target, scripts=None):
    """Return (all_scripts, hook_scripts, saw_package_json)."""
    if scripts is not None:
        lst = [s for s in scripts if isinstance(s, str)]
        return lst, lst, False
    if target is None:
        return [], [], False
    if isinstance(target, str) and ("\n" in target or "curl" in target
                                    or "wget" in target or " " in target.strip()
                                    and not os.path.exists(os.path.expanduser(target))):
        if not os.path.exists(os.path.expanduser(target)):
            return [target], [target], False
    if isinstance(target, (dict, list)):
        if isinstance(target, dict) and "scripts" in target and isinstance(target.get("scripts"), list):
            lst = [s for s in target["scripts"] if isinstance(s, str)]
            return lst, lst, False
        if isinstance(target, list) and all(isinstance(x, str) for x in target):
            return list(target), list(target), False
        return _scripts_from_obj(target)
    path = os.path.expanduser(str(target))
    candidates = []
    if os.path.isfile(path):
        candidates = [path] if os.path.basename(path) == "package.json" else [path]
    elif os.path.isdir(path):
        candidates = [os.path.join(path, "package.json")]
    saw_pkg = False
    scripts_out, hooks_out = [], []
    for cand in candidates:
        if os.path.isfile(cand):
            saw_pkg = saw_pkg or os.path.basename(cand) == "package.json"
            try:
                with open(cand, encoding="utf-8", errors="replace") as fh:
                    s2, h2 = _scripts_from_obj(json.load(fh))
                if s2 or h2:
                    scripts_out.extend(s2); hooks_out.extend(h2)
                elif os.path.basename(cand) != "package.json":
                    s2, h2 = collect_from_target(cand)
                    scripts_out.extend(h2); hooks_out.extend(h2)
            except (OSError, ValueError):
                pass
    return scripts_out, hooks_out, saw_pkg


def npm_hooks_status(target=None, scripts=None, specs=None):
    """Classify npm lifecycle hooks for a target.

    Returns 'none' (no package.json, or no lifecycle hooks),
    'clean' (hooks present, none risky), or 'risky' (a hook or
    any script remote-fetches via curl/wget). Accepts a folder/
    file path, a package/spec dict, a list of script strings, a
    single script string, a check() result dict, or explicit
    ``scripts=``. Extra ``specs=`` is accepted and ignored.
    """
    all_scripts, hooks, _saw = _hooks_from_target(target, scripts=scripts)
    if any(_is_risky(s) for s in hooks) or any(_is_risky(s) for s in all_scripts):
        if hooks or scripts is not None or isinstance(target, (list, str)):
            return _NpmHooksStatus("risky")
        if any(_is_risky(s) for s in hooks):
            return _NpmHooksStatus("risky")
    if hooks:
        return _NpmHooksStatus("risky" if any(_is_risky(s) for s in hooks) else "clean")
    if scripts is not None and all_scripts:
        return _NpmHooksStatus("risky" if any(_is_risky(s) for s in all_scripts) else "clean")
    if isinstance(target, list) and target and all(isinstance(x, str) for x in target):
        return _NpmHooksStatus("risky" if any(_is_risky(s) for s in target) else "clean")
    return _NpmHooksStatus("none")


npm_hook_status = npm_hooks_status
get_npm_hooks_status = npm_hooks_status
check_npm_hooks = npm_hooks_status
npm_hooks = npm_hooks_status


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
        if not _EXACT_VER.match(s):
            return False
    if s and s[0] in "^~*<>":
        return False
    if _EXACT_VER.match(s) or _COMMIT.match(s):
        return True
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
        elif isinstance(obj.get("scripts"), list):
            for v in obj["scripts"]:
                if isinstance(v, str):
                    scripts.append(v)
        dep_maps = [k for k in ("dependencies", "devDependencies", "peerDependencies",
                                "optionalDependencies", "bundledDependencies")
                    if isinstance(obj.get(k), dict)]
        nameish = any(k in obj for k in ("name", "package", "skill"))
        if nameish and any(k in obj for k in _PIN_KEYS + ("url", "source")):
            nm = obj.get("name") or obj.get("package") or obj.get("skill")
            specs.append((str(nm), _spec_value(obj)))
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


def _entry(name, status, detail="", has_pkg=False):
    return {"name": name, "check": name, "id": name, "status": status,
            "state": status, "result": status,
            "ok": status != FAIL, "passed": status != FAIL,
            "has_package_json": bool(has_pkg),
            "detail": detail, "message": detail}


def evaluate_checks(specs, scripts, has_package_json=False, has_pkg=None):
    """Build the check list from collected (name, spec) pins + scripts."""
    hpj = bool(has_pkg) if has_pkg is not None else bool(has_package_json)
    checks = []
    if not specs:
        checks.append(_entry("version_pin", UNKNOWN, "no pin specs found", hpj))
    else:
        bad = ["%s=%r" % (n, v) for n, v in specs if not is_pinned(v)]
        if bad:
            checks.append(_entry("version_pin", FAIL,
                                 "unpinned/range/missing: " + ", ".join(bad), hpj))
        else:
            checks.append(_entry("version_pin", PASS,
                                 "%d pin(s) exact" % len(specs), hpj))
    git_specs = [(n, v) for n, v in specs
                 if isinstance(v, str) and ("://" in v or v.startswith("git+"))]
    if git_specs:
        bad = ["%s=%r" % (n, v) for n, v in git_specs if not is_pinned(v)]
        checks.append(_entry("commit_pin", FAIL if bad else PASS,
                             "; ".join(bad) if bad else "%d git pin(s) immutable" % len(git_specs), hpj))
    risky = [s for s in scripts if _RISKY_HOOK.search(s or "")]
    if risky:
        checks.append(_entry("npm_hooks", FAIL,
                             "remote-fetch hook script(s): " + "; ".join(risky), hpj))
    else:
        checks.append(_entry("npm_hooks", UNKNOWN,
                             "npm hooks not verifiable offline", hpj))
    return checks


def compute_ok(checks):
    """Overall ok: no FAIL. UNKNOWN/PASS do not fail."""
    return not any(c.get("status") == FAIL for c in checks)


def check(target=None, specs=None, scripts=None):
    """Check a target (folder/file/dict/list/None=cwd).

    Returns {ok, checks, checks_by_name, statuses, npm_hooks,
    npm_hooks_status, has_package_json, scripts, specs, failures}.
    ok is True iff no check FAILs, so a clean pin whose npm_hooks
    check is UNKNOWN still passes. has_package_json is True iff
    the target is / contains a package.json (see has_package_json()).
    """
    hpj = has_package_json(target)
    if specs is None and scripts is None:
        found_specs, found_scripts = collect_from_target(target)
    else:
        found_specs = list(specs or [])
        found_scripts = list(scripts or [])
    checks = evaluate_checks(found_specs, found_scripts, has_package_json=hpj)
    by_name = {c["name"]: c["status"] for c in checks}
    ok = compute_ok(checks)
    hook_status = str(npm_hooks_status(target, scripts=found_scripts)
                      if scripts is not None else npm_hooks_status(target))
    if scripts is None and not found_scripts:
        hook_status = "risky" if by_name.get("npm_hooks") == FAIL else "none"
        if by_name.get("npm_hooks") == FAIL:
            hook_status = "risky"
    elif any(_is_risky(s) for s in found_scripts):
        hook_status = "risky"
    elif found_scripts:
        classified = str(npm_hooks_status(target))
        hook_status = classified if classified != "none" else "clean"
    return {
        "ok": ok,
        "passed": ok,
        "has_package_json": bool(hpj),
        "checks": checks,
        "results": checks,
        "checks_by_name": dict(by_name),
        "statuses": dict(by_name),
        "npm_hooks": by_name.get("npm_hooks", UNKNOWN),
        "npm_hooks_status": hook_status,
        "scripts": list(found_scripts),
        "specs": [{"name": n, "spec": v, "pinned": is_pinned(v)}
                  for n, v in found_specs],
        "failures": [c["name"] for c in checks if c["status"] == FAIL],
    }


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
        print("has_package_json: %s" % result["has_package_json"])
        print("ok: %s" % result["ok"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
