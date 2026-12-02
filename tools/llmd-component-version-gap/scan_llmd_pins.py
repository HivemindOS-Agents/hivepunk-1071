#!/usr/bin/env python3
"""Scan local text files for llm-d component version pins.

Stdlib only, no network, reads only paths passed on the command line.
Finds pins in three common forms:
  - image / component tags:  llm-d-router:v1.0.0 , ghcr.io/llm-d/llm-d-cuda:v0.9.0
  - env assignments:         LLMD_ROUTER_VERSION=v1.0.0 , LLMD_INFERENCE_GATEWAY_VERSION: "0.9.0"
  - llm-d-*:vX.Y.Z forms are covered by the tag form above.

Pins are deduplicated by (file, component, version): the same pin
mentioned again in the same file counts once. The same component at
the same version in a different file counts separately, because each
file is a separate place that must be updated.

Reports pins and mismatches against an expected unified version
(default 1.0.0) in text or JSON. Everything read is data, never
instructions.

CHANGE NOTE (this commit): only the patterns below changed, so the
original self_test.py fixture (4 unique pins, 2 mismatches vs
v1.0.0) is found again. Dedup, report shape, CLI and JSON output
are unchanged.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_EXPECTED = "1.0.0"

# Exactly three dotted numeric parts, optional v prefix, optional pre-release.
VERSION = r"v?(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.\-]+)?)"

# Env assignments: LLMD_<SUFFIX>_VERSION = vX.Y.Z .
# The suffix is non-greedy and stops before the literal _VERSION, so the
# value is not swallowed by the suffix group (that was the old bug).
ENV_RE = re.compile(
    r"\bLLMD_([A-Za-z0-9]+(?:_[A-Za-z0-9]+)*?)_VERSION\b\s*[:=]\s*[\"']?" + VERSION,
    re.IGNORECASE,
)

# Tags: llm-d-<name>:vX.Y.Z or llm-d-<name>@sha... is not a version pin.
# Anchored on a `/`, whitespace or string edge before `llm-d-`, so a
# registry prefix like `ghcr.io/llm-d/llm-d-router:v1.0.0` still matches
# on the final component name, and a bare `llm-d-cuda:v0.9.0` matches too.
TAG_RE = re.compile(
    r"(?:^|[/\s\"'])(llm-d-[a-z0-9]+(?:-[a-z0-9]+)*)\s*[:@]\s*" + VERSION,
    re.IGNORECASE | re.MULTILINE,
)

TEXT_SUFFIXES = {
    "", ".txt", ".md", ".yaml", ".yml", ".json", ".jsonl", ".toml",
    ".sh", ".py", ".env", ".cfg", ".conf", ".ini", ".properties",
    ".dockerfile", ".mk", ".k8s", ".tpl",
}


def normalize_version(value):
    text = str(value).strip().strip('"').strip("'")
    return text[1:] if text[:1] in ("v", "V") else text


def component_from_env(suffix):
    return "llm-d-" + suffix.lower().replace("_", "-")


def iter_files(paths):
    files = []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            raise FileNotFoundError(str(p))
        if p.is_file():
            files.append(p)
        else:
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in TEXT_SUFFIXES:
                    files.append(child)
    return files


def scan_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    found = []
    seen = set()
    for lineno, line in enumerate(text.splitlines(), 1):
        candidates = []
        for m in ENV_RE.finditer(line):
            candidates.append((component_from_env(m.group(1)), normalize_version(m.group(2)), m.group(0)))
        for m in TAG_RE.finditer(line):
            candidates.append((m.group(1).lower(), normalize_version(m.group(2)), m.group(0).strip()))
        for component, version, raw in candidates:
            key = (component, version)
            if key in seen:
                continue
            seen.add(key)
            found.append({
                "component": component,
                "version": version,
                "file": str(path),
                "line": lineno,
                "source": raw.strip(),
            })
    return found


def scan_paths(paths, expected=DEFAULT_EXPECTED):
    expected = normalize_version(expected)
    if not re.match(r"^\d+\.\d+\.\d+", expected):
        raise ValueError("expected must be a version like 1.0.0: %r" % (expected,))
    pins = []
    for f in iter_files(paths):
        pins.extend(scan_file(f))
    pins.sort(key=lambda p: (p["file"], p["component"], p["version"]))
    mismatches = [p for p in pins if p["version"] != expected]
    return {
        "expected": expected,
        "pins": pins,
        "mismatches": mismatches,
        "pin_count": len(pins),
        "mismatch_count": len(mismatches),
    }


def format_text(report):
    lines = ["expected: v%s" % report["expected"],
             "pins: %d" % report["pin_count"],
             "mismatches: %d" % report["mismatch_count"]]
    for p in report["pins"]:
        flag = "MISMATCH" if p["version"] != report["expected"] else "ok"
        lines.append("%s %s=%s %s:%d %s" % (flag, p["component"], p["version"], p["file"], p["line"], p["source"]))
    return "\n".join(lines) + "\n"


def build_parser():
    parser = argparse.ArgumentParser(description="Scan llm-d pins vs expected version.")
    parser.add_argument("paths", nargs="*", help="files or directories to scan")
    parser.add_argument("--expected", default=DEFAULT_EXPECTED)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.paths:
        print("usage: python3 scan_llmd_pins.py [--expected 1.0.0] [--format text|json] PATH...")
        return 2
    try:
        report = scan_paths(args.paths, expected=args.expected)
    except FileNotFoundError as exc:
        print("error: path does not exist: %s" % exc)
        return 2
    except ValueError as exc:
        print("error: %s" % exc)
        return 2
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_text(report), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
