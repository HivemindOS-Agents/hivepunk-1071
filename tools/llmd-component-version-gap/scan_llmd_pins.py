#!/usr/bin/env python3
"""Report component version gaps between KServe and llm-d pins.

Reads only user-supplied pin files (no network, no subprocess,
no system changes) and reports every component whose pinned
version differs between a KServe source and an llm-d source,
plus pins present in only one source.

Pin file shapes understood (all offline text parsing):
  YAML / env / Makefile style:  key: value   or   key=value
  JSON / JSONL:                 {"name": ..., "version": ...}
                                or {"key": "value"} objects
  Image references:             ghcr.io/llm-d/llm-d-router:v1.0.0
                                ghcr.io/llm-d/llm-d-router@sha256:...
  Plain lines:                  llm-d-router v1.0.0

Component identity is the final path segment, so the same
component pinned under different registries/namespaces in the
two sources still matches (e.g. a KServe `llm-d-router` pin and
an llm-d `ghcr.io/llm-d/llm-d-router` pin). Version keys such
as `llm-d-router_VERSION` or `llm-d-router-image` normalise to
`llm-d-router`. Version strings are compared as written
(after stripping quotes/whitespace), case-insensitively for
the `v` prefix, so `v1.0.0` and `1.0.0` are NOT equal unless
they are written the same - the report shows both as written.

Usage:
  python3 scan_llmd_pins.py [--json] KSERVE_FILE LLMD_FILE
  python3 scan_llmd_pins.py [--json] --expected v1.0.0 FILE
Exit codes: 0 no mismatches, 1 mismatches found, 2 usage or
unreadable file. Stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

GENERIC_KEYS = {"image", "images", "version", "versions", "tag",
                "digest", "name", "component", "components",
                "kserve", "llm-d", "llmd", "pin", "pins"}
_VERSIONISH = re.compile(r"^v?\d+(?:[._-][A-Za-z0-9._-]+)*$")
_DIGESTISH = re.compile(r"^(?:sha256:)?[0-9a-fA-F]{16,}$")
_IMAGE_RE = re.compile(
    r"\b((?:[A-Za-z0-9][A-Za-z0-9.-]*/)+[A-Za-z0-9][A-Za-z0-9._-]*)"
    r"(?::([^\s\"',\}\]\(]+)|@((?:sha256:)?[0-9a-fA-F]{16,}))")
_KEYVAL_RE = re.compile(
    r"^\s*[-\"']?([A-Za-z0-9][A-Za-z0-9._/-]*)[\"']?\s*[:=]\s*"
    r"[\"']?([^\s\"',\}\]]+)")
_PLAIN_RE = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9._/-]*(?:/[A-Za-z0-9._-]+)*)"
    r"\s+v?\d+(?:[._-][A-Za-z0-9._-]+)*\s*$")
_PLAIN_VERSION_RE = re.compile(r"\s+(v?\d+(?:[._-][A-Za-z0-9._-]+)*)\s*$")


def normalise_component(raw):
    """Final path segment, lowercased, version/image suffixes cut."""
    name = str(raw).strip().strip("\"'").lower()
    name = name.rstrip("/")
    if "/" in name:
        name = name.rsplit("/", 1)[-1]
    for suffix in ("_version", "-version", "_image", "-image",
                   "_tag", "-tag", "_pin", "-pin"):
        if name.endswith(suffix) and len(name) > len(suffix):
            name = name[: -len(suffix)]
            break
    return name


def _looks_like_version(value):
    v = str(value).strip().strip("\"'")
    return bool(_VERSIONISH.match(v) or _DIGESTISH.match(v))


def _clean_version(value):
    return str(value).strip().strip("\"'").rstrip(",;)")


def _record(pins, raw_component, version):
    comp = normalise_component(raw_component)
    ver = _clean_version(version)
    if not comp or not ver or comp in GENERIC_KEYS:
        return
    if comp in pins and pins[comp] != ver:
        # Keep both visible: a repeated pin with a new value is a
        # conflict inside one file; last value wins for comparison
        # but the earlier value is preserved in the key note.
        pins[comp + "#conflict:" + pins[comp]] = ver
    pins[comp] = ver


def _pins_from_json_obj(obj, pins):
    if isinstance(obj, dict):
        name = obj.get("name") or obj.get("component") or obj.get("key")
        version = obj.get("version") or obj.get("tag") or obj.get("pin")
        if name is not None and version is not None and _looks_like_version(version):
            _record(pins, name, version)
        for key, value in obj.items():
            if isinstance(value, (dict, list)):
                _pins_from_json_obj(value, pins)
            elif isinstance(value, str) and _looks_like_version(value):
                _record(pins, key, value)
    elif isinstance(obj, list):
        for item in obj:
            _pins_from_json_obj(item, pins)


def parse_pins(text):
    """Parse pin text into {component: version}. Last pin wins."""
    pins = {}
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "//")):
            continue
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                _pins_from_json_obj(json.loads(stripped), pins)
                continue
            except (ValueError, TypeError):
                pass  # fall through to text patterns
        matched_image = False
        for m in _IMAGE_RE.finditer(line):
            version = m.group(2) or m.group(3)
            if version and _looks_like_version(version):
                _record(pins, m.group(1), version)
                matched_image = True
        if matched_image:
            continue
        kv = _KEYVAL_RE.match(line)
        if kv and _looks_like_version(kv.group(2)):
            _record(pins, kv.group(1), kv.group(2))
            continue
        plain = _PLAIN_RE.match(line)
        if plain:
            ver = _PLAIN_VERSION_RE.search(line)
            if ver:
                _record(pins, plain.group(1), ver.group(1))
    return pins


def parse_file(path):
    """Parse one pin file; unreadable files give ({}, error)."""
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {}, "%s: %s" % (type(exc).__name__, exc)
    return parse_pins(text), None


def _norm_version(value):
    return _clean_version(value).lower()


def compare_pins(left, right, left_label="left", right_label="right"):
    """Compare two pin dicts; return a report dict."""
    left_keys = set(left)
    right_keys = set(right)
    mismatches = []
    for comp in sorted(left_keys & right_keys):
        if _norm_version(left[comp]) != _norm_version(right[comp]):
            mismatches.append({"component": comp, "type": "different",
                               left_label: left[comp], right_label: right[comp]})
    for comp in sorted(left_keys - right_keys):
        mismatches.append({"component": comp, "type": "only_in_" + left_label,
                           left_label: left[comp], right_label: None})
    for comp in sorted(right_keys - left_keys):
        mismatches.append({"component": comp, "type": "only_in_" + right_label,
                           left_label: None, right_label: right[comp]})
    mismatches.sort(key=lambda m: (m["component"], m["type"]))
    return {"left_label": left_label, "right_label": right_label,
            "left_pins": dict(sorted(left.items())),
            "right_pins": dict(sorted(right.items())),
            "mismatches": mismatches,
            "mismatch_count": len(mismatches),
            "components_compared": len(left_keys & right_keys)}


def compare_to_expected(pins, expected, label="expected"):
    expected_pins = {comp: expected for comp in pins}
    return compare_pins(pins, expected_pins, left_label="pins",
                        right_label=label)


def format_report(report):
    lines = []
    for comp in sorted(set(report["left_pins"]) | set(report["right_pins"])):
        left_v = report["left_pins"].get(comp)
        right_v = report["right_pins"].get(comp)
        tag = "[ok]" if left_v is not None and right_v is not None and _norm_version(left_v) == _norm_version(right_v) else "[MISMATCH]"
        lines.append("  %s %s %s" % (comp, left_v if left_v is not None else "-", tag))
        if right_v is not None and left_v != right_v:
            lines.append("    %s: %s" % (report["right_label"], right_v))
    lines.append("mismatches: %d" % report["mismatch_count"])
    for m in report["mismatches"]:
        lines.append("  %s (%s): %s=%s %s=%s" % (
            m["component"], m["type"], report["left_label"],
            m[report["left_label"]], report["right_label"],
            m[report["right_label"]]))
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(
        description="Report pins that differ between KServe and llm-d sources.")
    p.add_argument("files", nargs="*", help="KSERVE_FILE LLMD_FILE, or one file with --expected")
    p.add_argument("--expected", default=None)
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.expected:
        if len(args.files) != 1:
            print("usage: python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...")
            return 2
        pins, error = parse_file(args.files[0])
        if error:
            print("error: %s" % error)
            return 2
        report = compare_to_expected(pins, args.expected)
    else:
        if len(args.files) != 2:
            print("usage: python3 scan_llmd_pins.py [--json] KSERVE_FILE LLMD_FILE")
            return 2
        left, left_err = parse_file(args.files[0])
        right, right_err = parse_file(args.files[1])
        if left_err or right_err:
            print("error: %s" % (left_err or right_err))
            return 2
        report = compare_pins(left, right, left_label="kserve",
                              right_label="llm-d")
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 1 if report["mismatch_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
