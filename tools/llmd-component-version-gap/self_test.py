#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp fixtures only."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scan_llmd_pins as s

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "a.yaml").write_text(
            "image: ghcr.io/llm-d/llm-d-router:v1.0.0\n"
            "image: ghcr.io/llm-d/llm-d-router:v1.0.0\n"
            "image: llm-d-cuda:v0.9.0\n", encoding="utf-8")
        (root / "b.env").write_text(
            "LLMD_ROUTER_VERSION=v1.0.0\n"
            "LLMD_INFERENCE_GATEWAY_VERSION=v0.9.0\n", encoding="utf-8")
        (root / "empty.txt").write_text("nothing pinned here\n", encoding="utf-8")
        report = s.scan_paths([str(root)])
        check(report["pin_count"] == 4, "four pins found")
        check(report["mismatch_count"] == 2, "two mismatches vs v1.0.0")
        comps = sorted((p["component"], p["version"]) for p in report["pins"])
        check(comps == [("llm-d-cuda", "0.9.0"), ("llm-d-inference-gateway", "0.9.0"),
                        ("llm-d-router", "1.0.0"), ("llm-d-router", "1.0.0")],
              "pins are router x2 files, cuda, gateway")
        check(s.scan_paths([str(root)], expected="0.9.0")["mismatch_count"] == 2,
              "custom expected changes mismatch count")
        check(all(p["version"] != "1.0.0" or p["component"] == "llm-d-router"
                  for p in s.scan_paths([str(root)], expected="0.9.0")["mismatches"]),
              "custom expected mismatches are routers")
        # Deduplication: duplicate router line in a.yaml counted once.
        a_only = s.scan_paths([str(root / "a.yaml")])
        check(a_only["pin_count"] == 2, "duplicate pin in one file deduplicated")
        check(s.scan_paths([str(root / "empty.txt")])["pin_count"] == 0, "no pins in empty file")
        check(s.main([str(root / "empty.txt")]) == 0, "CLI exit 0 when no pins")
        check(s.main([str(root / "missing")]) == 2, "CLI exit 2 on missing path")
        text = s.format_text(report)
        check("pins: 4" in text and "mismatches: 2" in text, "text format reports count")
        check("llm-d-cuda" in text, "text format names component")
        json.dumps(report)
        check(True, "report is JSON-serializable")
        check(json.loads(json.dumps(report))["pin_count"] == 4, "JSON round-trip keeps count")
        check(s.normalize_version("v1.0.0") == "1.0.0", "normalize strips v")
        check(s.component_from_env("INFERENCE_GATEWAY") == "llm-d-inference-gateway",
              "env suffix maps to component")
        print("mismatches: %d" % report["mismatch_count"])
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
