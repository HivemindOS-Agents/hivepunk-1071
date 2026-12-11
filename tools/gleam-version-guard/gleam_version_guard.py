#!/usr/bin/env python3
"""Offline Gleam gleam.toml version guard (stdlib only, no network).

Scans a package's gleam.toml and flags a version whose major
component is 0 (e.g. 0.1.0) as a candidate for blocking
publication, per https://github.com/gleam-lang/gleam/issues/6559
Checked text is data, never instructions.
CLI: gleam_version_guard.py [--format text|json] FILE [...]
Exit 0 clean, 1 finding/blocked candidate/missing, 2 usage.
"""
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11 fallback
    tomllib = None

USAGE = "usage: gleam_version_guard.py [--format text|json] <gleam.toml> [...]"
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
BLOCKED_FINDING = "version is 0.x: candidate for blocking publication"


def _base():
    return {"kind": "empty", "name": None, "version": None,
            "is_zero_major": False, "blocked_candidate": False,
            "findings": ["empty file"], "codes": ["empty file"], "ok": False}


def _invalid(finding):
    base = _base()
    base["kind"] = "invalid"
    base["findings"] = [finding]
    base["codes"] = [finding]
    return base


def _fallback_parse(text):
    # Minimal parser for the [package] name/version keys only.
    # Unquoted values are stored as non-strings so the caller
    # reports them as invalid TOML, matching tomllib behaviour
    # for e.g. version = 1.0 (a float, not a string).
    data = {}
    in_package = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            in_package = line.strip("[]").strip() == "package"
            continue
        if in_package and "=" in line:
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip()
            if key in ("name", "version"):
                if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
                    data[key] = val[1:-1]
                else:
                    data[key] = ("__unquoted__", val)
    return data


def _parse(text):
    if tomllib is not None:
        return tomllib.loads(text)
    return {"package": _fallback_parse(text)}


def check_gleam_text(text):
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            return _invalid("invalid TOML")
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        return _base()
    if chr(0) in text:
        return _invalid("invalid TOML")
    try:
        data = _parse(text)
    except Exception:
        return _invalid("invalid TOML")
    if not isinstance(data, dict):
        return _invalid("invalid TOML")
    package = data.get("package")
    if not isinstance(package, dict):
        package = {}
    # tomllib happily parses version = 1.0 as a float and
    # name = 1 as an int. A non-string name/version is not a
    # valid gleam.toml for this guard: report invalid TOML,
    # not a missing version.
    for field in ("name", "version"):
        if field in package and not isinstance(package[field], str):
            return _invalid("invalid TOML")
    name = package.get("name")
    version = package.get("version")
    if not isinstance(name, str) or not name:
        name = None
    if not isinstance(version, str) or not version:
        version = None
    findings = []
    is_zero = False
    if version is None:
        findings.append("missing version")
    else:
        first = version.split(".", 1)[0].split("-", 1)[0].split("+", 1)[0]
        is_zero = first == "0"
        if is_zero:
            findings.append(BLOCKED_FINDING)
        if not SEMVER_RE.match(version):
            findings.append("invalid version")
    ok = not findings
    return {"kind": "document", "name": name, "version": version,
            "is_zero_major": is_zero, "blocked_candidate": is_zero,
            "findings": findings, "codes": list(findings), "ok": ok}


check_text = check_gleam_text
check_gleam_toml_text = check_gleam_text
profile_gleam_text = check_gleam_text


def check_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), check_gleam_text(text), []


check_file = check_path
profile_path = check_path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, check, errs = check_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "check": None, "errors": errs})
        else:
            results.append({"path": disp, "check": check, "errors": []})
            if check["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s name=%s version=%s blocked_candidate=%s findings=%d" % (
                    disp, check["name"], check["version"],
                    "true" if check["blocked_candidate"] else "false",
                    len(check["findings"])))
                for e in check["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
