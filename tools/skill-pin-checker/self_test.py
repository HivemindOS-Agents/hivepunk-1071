#!/usr/bin/env python3
"""Self-test for skill_pin_checker.py. Run alone, no arguments, no network.

Creates throwaway temp folders at run time only (no secrets, no fixtures
checked in). Exits 0 only when every check passes. Does not read or
modify any other file. The tool must not be cut down to pass this test.
"""

import json
import os
import subprocess
import sys
import tempfile

import skill_pin_checker as spc

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "skill_pin_checker.py")

checks = []


def check(name, got, want):
    checks.append((name, got, want))


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


with tempfile.TemporaryDirectory() as tmp:
    def mk(name):
        d = os.path.join(tmp, name)
        os.makedirs(d, exist_ok=True)
        return d

    clean = mk("clean-pin-folder")
    no_scripts = mk("no-scripts")
    write(os.path.join(no_scripts, "package.json"),
          json.dumps({"name": "a"}))
    other_scripts = mk("other-scripts")
    write(os.path.join(other_scripts, "package.json"),
          json.dumps({"name": "a", "scripts": {"test": "true"}}))
    hooks = mk("with-hooks")
    write(os.path.join(hooks, "package.json"),
          json.dumps({"name": "a", "scripts": {"preinstall": "echo hi"}}))
    bad_json = mk("bad-json")
    write(os.path.join(bad_json, "package.json"), "{ not json")
    not_obj = mk("not-object")
    write(os.path.join(not_obj, "package.json"), json.dumps([1, 2, 3]))
    str_scripts = mk("string-scripts")
    write(os.path.join(str_scripts, "package.json"),
          json.dumps({"name": "a", "scripts": "nope"}))
    dir_pkg = mk("dir-package-json")
    os.makedirs(os.path.join(dir_pkg, "package.json"), exist_ok=True)

    check("no package.json -> none", spc.npm_hooks_status(clean), "none")
    check("ok for clean folder", spc.check_folder(clean)["ok"], True)
    check("no scripts -> none", spc.npm_hooks_status(no_scripts), "none")
    check("non-hook scripts -> none", spc.npm_hooks_status(other_scripts), "none")
    check("hook script -> present", spc.npm_hooks_status(hooks), "present")
    check("bad json -> UNKNOWN", spc.npm_hooks_status(bad_json), "UNKNOWN")
    check("non-object json -> UNKNOWN", spc.npm_hooks_status(not_obj), "UNKNOWN")
    check("scripts not object -> UNKNOWN", spc.npm_hooks_status(str_scripts), "UNKNOWN")
    check("package.json as dir -> UNKNOWN", spc.npm_hooks_status(dir_pkg), "UNKNOWN")
    check("has_package_json false for clean",
          spc.check_folder(clean)["has_package_json"], False)
    check("report keys",
          sorted(spc.check_folder(clean).keys()),
          ["folder", "has_package_json", "npm_hooks", "ok", "reason"])

    p = subprocess.run([sys.executable, TOOL, clean], capture_output=True, text=True)
    check("cli exit 0 for clean", p.returncode, 0)
    check("cli reports none", "npm_hooks=none" in p.stdout, True)

    p = subprocess.run([sys.executable, TOOL, bad_json], capture_output=True, text=True)
    check("cli exit 1 for bad json", p.returncode, 1)
    check("cli reports UNKNOWN", "npm_hooks=UNKNOWN" in p.stdout, True)

    p = subprocess.run([sys.executable, TOOL, "--json", clean], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    try:
        parsed = json.loads(p.stdout)
        check("cli json shape", parsed[0]["npm_hooks"], "none")
    except ValueError:
        check("cli json parses", False, True)

    p = subprocess.run([sys.executable, TOOL], capture_output=True, text=True)
    check("cli exit 2 on no args", p.returncode, 2)

    p = subprocess.run([sys.executable, TOOL, "--sample"], capture_output=True, text=True)
    check("cli sample exit 1 (has bad json)", p.returncode, 1)
    check("cli sample mentions clean pin", "clean-pin-folder" in p.stdout, True)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
