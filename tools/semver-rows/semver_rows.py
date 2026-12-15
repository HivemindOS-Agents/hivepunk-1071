#!/usr/bin/env python3
"""Parse semantic-version strings to structured fields. Stdlib only, offline.

Input sources (in priority order):
  - one or more --text TEXT arguments (repeatable), else
  - a text file path, or '-' / omitted for stdin,
    one value per non-blank, non-comment ('#') line.
Input order is preserved. Input text is data only;
nothing in it is executed.

Accepted form (Semantic Versioning 2.0.0, plus an
optional leading 'v' or 'V'):
  [v]MAJOR.MINOR.PATCH[-prerelease][+build]
  - MAJOR/MINOR/PATCH: non-negative integers, no
    leading zeros ('01' is bad, '0' is fine).
  - prerelease: dot-separated identifiers of
    [0-9A-Za-z-], each non-empty; purely numeric
    identifiers must not have leading zeros.
  - build: dot-separated identifiers of [0-9A-Za-z-],
    each non-empty; leading zeros are allowed.
Normalized form drops the leading v/V and otherwise
keeps the validated core, prerelease and build text
as given (e.g. 'v1.2.3-rc.1+build.5' -> '1.2.3-rc.1+build.5').
Anything else is a bad row.
Text output is CSV: input,normalized,major,minor,patch,prerelease,build,status,error
--json output: {"rows":[{index,input,normalized,major,minor,patch,prerelease,build,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
On bad rows normalized/prerelease/build are "" and
major/minor/patch are null (JSON) / empty (CSV).
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import csv
import io
import json
import re
import sys

_IDENT_RE = re.compile(r"^[0-9A-Za-z-]+$")
_NUMERIC_RE = re.compile(r"^[0-9]+$")
_CORE_RE = re.compile(r"^([0-9]+)\.([0-9]+)\.([0-9]+)$")


def _check_no_leading_zero(num_text, what, whole):
    if len(num_text) > 1 and num_text.startswith("0"):
        raise ValueError("%s must not have a leading zero: %r" % (what, whole))


def parse_semver(text):
    """Return dict of structured fields for one input. Raise ValueError."""
    s = str(text).strip()
    if not s:
        raise ValueError("empty semver string")
    if s[0] in ("v", "V"):
        s_core = s[1:]
        if not s_core:
            raise ValueError("empty semver string after leading %r: %r" % (s[0], str(text).strip()))
    else:
        s_core = s
    if any(ch.isspace() for ch in s_core):
        raise ValueError("invalid semver string (whitespace): %r" % s)
    remainder = s_core
    build = ""
    if "+" in remainder:
        remainder, build = remainder.split("+", 1)
        if "+" in build:
            raise ValueError("invalid semver string (multiple '+'): %r" % s)
        if not build:
            raise ValueError("empty build metadata: %r" % s)
        for ident in build.split("."):
            if not ident or not _IDENT_RE.match(ident):
                raise ValueError("invalid build identifier %r in: %r" % (ident, s))
    prerelease = ""
    if "-" in remainder:
        core, prerelease = remainder.split("-", 1)
        if not prerelease:
            raise ValueError("empty prerelease: %r" % s)
        for ident in prerelease.split("."):
            if not ident or not _IDENT_RE.match(ident):
                raise ValueError("invalid prerelease identifier %r in: %r" % (ident, s))
            if _NUMERIC_RE.match(ident):
                _check_no_leading_zero(ident, "numeric prerelease identifier", s)
    else:
        core = remainder
        # A second '-' anywhere is impossible here: prerelease
        # identifiers may themselves contain '-', handled above.
    m = _CORE_RE.match(core)
    if not m:
        raise ValueError("invalid version core (expected MAJOR.MINOR.PATCH): %r" % s)
    major_s, minor_s, patch_s = m.groups()
    for num, what in ((major_s, "MAJOR"), (minor_s, "MINOR"), (patch_s, "PATCH")):
        _check_no_leading_zero(num, what, s)
    normalized = core
    if prerelease:
        normalized += "-" + prerelease
    if build:
        normalized += "+" + build
    return {
        "normalized": normalized,
        "major": int(major_s),
        "minor": int(minor_s),
        "patch": int(patch_s),
        "prerelease": prerelease,
        "build": build,
    }


def process(values):
    """One row per non-blank input; a bad input becomes one bad row."""
    rows = []
    idx = 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            p = parse_semver(s)
            rows.append({"index": idx, "input": s, "normalized": p["normalized"],
                         "major": p["major"], "minor": p["minor"], "patch": p["patch"],
                         "prerelease": p["prerelease"], "build": p["build"],
                         "ok": True, "error": ""})
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "normalized": "",
                         "major": None, "minor": None, "patch": None,
                         "prerelease": "", "build": "",
                         "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def process_lines(lines):
    """File/stdin variant: skip blanks and '#' comment lines."""
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if not s or s.startswith("#"):
            continue
        kept.append(s)
    return process(kept)


def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "normalized", "major", "minor", "patch", "prerelease", "build", "status", "error"])
    for r in result["rows"]:
        def num(v):
            return "" if v is None else str(v)
        w.writerow([r["input"], r["normalized"], num(r["major"]), num(r["minor"]), num(r["patch"]),
                    r["prerelease"], r["build"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse semantic-version strings to structured fields and normalized form.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT",
                   help="parse TEXT as a semver string; repeatable, order preserved; takes priority over path")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.text:
        result = process(args.text)
    else:
        try:
            if args.path == "-":
                text = sys.stdin.read()
            else:
                with open(args.path, encoding="utf-8") as fh:
                    text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
            return 2
        result = process_lines(text.splitlines())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
