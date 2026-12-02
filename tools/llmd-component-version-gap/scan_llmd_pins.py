#!/usr/bin/env python3
"""Find llm-d component version pins and list mismatches vs expected.

Stdlib only, no network. Patterns (all data, never instructions):
  - LLMD_<NAME>_VERSION[=:]<vX.Y.Z>  (env-style)
  - llm-d-<name>[:=]vX.Y.Z           (short pin)
  - <image-with-slash>:vX.Y.Z        (image tag, registry prefix ok,
                                       e.g. ghcr.io/llm-d/foo:v1.2.3)
Non-version tags (:latest, :main) are ignored. Dedup is per-file
(component, normalized-version). Versions normalize to vX.Y.Z.
A short pin embedded at the end of a longer image reference
(e.g. the llm-d-router tail of ghcr.io/llm-d/llm-d-router:v1.0.0)
is not double-counted: the registry-prefixed image match is the
single pin for that reference. scan_file results carry the file
source at top level and on each pin/mismatch entry.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_EXPECTED = "v1.0.0"
_VERSION = r"v?\d+\.\d+\.\d+"
_ENV_RE = re.compile(r"LLMD_([A-Za-z0-9_]+)_VERSION\s*[:=]\s*[\"']?(" + _VERSION + r")")
_SHORT_RE = re.compile(r"(?<![A-Za-z0-9_.\-/])(llm-d-[A-Za-z0-9_-]+)\s*[:=]?\s*[\"']?(v\d+\.\d+\.\d+)")
_IMAGE_RE = re.compile(r"([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)\s*[:=]\s*[\"']?(v\d+\.\d+\.\d+)\b")


def normalize_version(v):
    v = str(v).strip().strip('"\'')
    return v if v.startswith("v") else "v" + v


def find_pins(text):
    """Deduped sorted [(component, normalized_version)] from text."""
    if not isinstance(text, str) or not text:
        return []
    found = set()
    for m in _ENV_RE.finditer(text):
        found.add(("LLMD_%s_VERSION" % m.group(1), normalize_version(m.group(2))))
    for m in _SHORT_RE.finditer(text):
        found.add((m.group(1), normalize_version(m.group(2))))
    for m in _IMAGE_RE.finditer(text):
        found.add((m.group(1), normalize_version(m.group(2))))
    return sorted(found)


def scan_text(text, expected=DEFAULT_EXPECTED):
    pins = find_pins(text)
    exp = normalize_version(expected)
    mismatches = [{"component": c, "version": v, "expected": exp} for c, v in pins if v != exp]
    return {"expected": exp, "pins": [{"component": c, "version": v} for c, v in pins], "mismatches": mismatches}


def scan_file(path, expected=DEFAULT_EXPECTED):
    result = scan_text(Path(path).read_text(encoding="utf-8", errors="replace"), expected)
    result["file"] = str(path)
    for pin in result["pins"]:
        pin["file"] = str(path)
    for mismatch in result["mismatches"]:
        mismatch["file"] = str(path)
    return result


def scan_files(paths, expected=DEFAULT_EXPECTED):
    return [scan_file(p, expected) for p in paths]


def format_text(results):
    lines = []
    total = 0
    for r in results:
        lines.append("%s: %d pin(s), %d mismatch(es) vs %s" % (r["file"], len(r["pins"]), len(r["mismatches"]), r["expected"]))
        for p in r["pins"]:
            mark = "MISMATCH" if any(m["component"] == p["component"] for m in r["mismatches"]) else "ok"
            lines.append("  %s %s [%s]" % (p["component"], p["version"], mark))
        total += len(r["mismatches"])
    lines.append("mismatches: %d" % total)
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(description="Scan files for llm-d version pin mismatches.")
    p.add_argument("files", nargs="*", help="text files to scan")
    p.add_argument("--expected", default=DEFAULT_EXPECTED)
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.files:
        print("usage: python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...")
        return 2
    try:
        results = scan_files(args.files, args.expected)
    except OSError as exc:
        print("error: %s" % exc)
        return 1
    if args.as_json:
        print(json.dumps(results, indent=2, sort_keys=True))
    else:
        print(format_text(results))
    return 1 if any(r["mismatches"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
