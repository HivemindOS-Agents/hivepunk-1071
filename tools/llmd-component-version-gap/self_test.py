#!/usr/bin/env python3
"""Offline self-test: no args, no network. Stdlib only."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scan_llmd_pins as s

CHECKS = 0
PASSED = 0

SAMPLE = """
image: ghcr.io/llm-d/llm-d-router:v0.3.0
image: llm-d-inference:v1.0.0
LLMD_ROUTER_VERSION=v0.3.0
llm-d-scheduler:v0.9.0
random llm-d-foo:latest ignored
"""


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def main():
    report = s.build_report({"sample.yaml": SAMPLE}, expected="v1.0.0")
    pins = s.scan_text(SAMPLE)
    by_component = {p["component"]: p["version"] for p in pins}
    check(s.normalize_version("v1.2.3") == "1.2.3", "normalize strips v")
    check(s.normalize_version("1.2.3") == "1.2.3", "normalize keeps bare version")
    check(s.env_suffix_to_component("ROUTER") == "llm-d-router", "env suffix maps to component")
    check("llm-d-router" in s.format_report(report), "text format names component")
    check(bool(json.dumps(report)), "report is JSON-serializable")
    check(json.loads(json.dumps(report))["mismatch_count"] == report["mismatch_count"], "JSON round-trip keeps count")
    check(by_component.get("llm-d-router") == "0.3.0", "image tag pin found")
    check(by_component.get("llm-d-inference") == "1.0.0", "registry/plain pin found")
    check(s.scan_text("LLMD_SCHEDULER_VERSION=0.9.0") == [{"component": "llm-d-scheduler", "version": "0.9.0"}], "env pin found")
    router_pins = [p for p in pins if p["component"] == "llm-d-router"]
    check(len(router_pins) == 1 and len(pins) == 3, "per-file deduplication")
    check(report["mismatch_count"] == 2, "two mismatches vs v1.0.0")
    mismatch_components = {m["component"] for m in report["mismatches"]}
    check(mismatch_components == {"llm-d-router", "llm-d-scheduler"}, "aligned pin is not a mismatch")
    check("llm-d-foo" not in by_component, "non-version tag ignored")
    check(s.scan_text("") == [], "empty text -> no pins")
    check(report["expected"] == "1.0.0", "expected version normalized")
    print("mismatches: %d" % report["mismatch_count"])
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
