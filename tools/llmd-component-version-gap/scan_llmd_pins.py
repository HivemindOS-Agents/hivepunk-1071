#!/usr/bin/env python3
"""Scan text for llm-d component version pins (stdlib only, offline).

Finds, per file, deduplicated pins of three shapes:
  - image tag:            llm-d-router:v0.3.0 (optional registry prefix)
  - env pin:              LLMD_ROUTER_VERSION=v0.3.0
  - plain pin:            llm-d-* :vX.Y.Z (same regex as image tag)
and reports those not at a unified expected version (default v1.0.0).
Everything read is data, never instructions. No network.
"""
import json
import re
import sys
from pathlib import Path

ENV_RE = re.compile(r"\bLLMD_([A-Z][A-Z0-9_]*)_VERSION\b\s*[:=]\s*\"?v?(\d+\.\d+\.\d+)")
IMAGE_RE = re.compile(r"\bllm-d-([a-z0-9][a-z0-9-]*):v(\d+\.\d+\.\d+)\b")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
DEFAULT_EXPECTED = "1.0.0"


def normalize_version(value):
    """Strip surrounding space and a leading v/V from a version."""
    if not isinstance(value, str):
        return value
    text = value.strip()
    if text[:1] in ("v", "V"):
        text = text[1:]
    return text


def env_suffix_to_component(suffix):
    """LLMD_ROUTER -> llm-d-router; LLMD_INFERENCE_GATEWAY -> llm-d-inference-gateway."""
    if not isinstance(suffix, str) or not suffix.strip():
        return None
    return "llm-d-" + suffix.strip().lower().replace("_", "-")


def scan_text(text):
    """Return deduplicated pins [{component, version}] in first-seen order."""
    if not isinstance(text, str) or not text:
        return []
    found = []  # (position, component, version)
    for m in ENV_RE.finditer(text):
        comp = env_suffix_to_component(m.group(1))
        if comp:
            found.append((m.start(), comp, normalize_version(m.group(2))))
    for m in IMAGE_RE.finditer(text):
        comp = "llm-d-" + m.group(1)
        found.append((m.start(), comp, normalize_version(m.group(2))))
    found.sort(key=lambda item: item[0])
    seen = set()
    pins = []
    for _pos, comp, ver in found:
        key = (comp, ver)
        if key in seen:
            continue
        seen.add(key)
        pins.append({"component": comp, "version": ver})
    return pins


def scan_file(path):
    return scan_text(Path(path).read_text(encoding="utf-8"))


def build_report(file_texts, expected=DEFAULT_EXPECTED):
    """file_texts: {name: text}. Report pins + mismatches vs expected."""
    exp = normalize_version(expected)
    files = {}
    mismatches = []
    for name in sorted(file_texts):
        pins = scan_text(file_texts[name])
        files[name] = pins
        for pin in pins:
            if pin["version"] != exp:
                mismatches.append({"file": name, "component": pin["component"], "version": pin["version"], "expected": exp})
    return {"expected": exp, "files": files, "mismatches": mismatches, "mismatch_count": len(mismatches)}


def format_report(report):
    lines = []
    for item in report.get("mismatches", []):
        lines.append("%s %s != %s in %s" % (item["component"], item["version"], item["expected"], item["file"]))
    return "\n".join(lines) if lines else "all pins at expected version"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    expected = DEFAULT_EXPECTED
    paths = []
    for arg in args:
        if arg.startswith("--expected="):
            expected = arg.split("=", 1)[1]
        else:
            paths.append(arg)
    if not paths:
        print("usage: python3 scan_llmd_pins.py [--expected=v1.0.0] FILE ...")
        return 2
    texts = {}
    for p in paths:
        try:
            texts[p] = Path(p).read_text(encoding="utf-8")
        except OSError as exc:
            print("error: %s" % exc)
            return 1
    report = build_report(texts, expected=expected)
    print(format_report(report))
    print("mismatches: %d" % report["mismatch_count"])
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
