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


SAMPLE = """LLMD_INFERENCE_VERSION=v0.2.0
LLMD_INFERENCE_VERSION=v0.2.0
image: llm-d-inference:v0.3.0
image: ghcr.io/llm-d/llm-d-router:v1.0.0
sidecar: example.com/foo:latest
"""


def main():
    pins = s.find_pins(SAMPLE)
    check(any(c == "LLMD_INFERENCE_VERSION" and v == "v0.2.0" for c, v in pins), "env pin found")
    check(any(c == "llm-d-inference" and v == "v0.3.0" for c, v in pins), "llm-d short pin found")
    check(any(c.endswith("llm-d-router") and v == "v1.0.0" for c, v in pins), "registry-prefixed image tag found")
    check(pins.count(("LLMD_INFERENCE_VERSION", "v0.2.0")) == 1, "per-file deduplication")
    result = s.scan_text(SAMPLE, "v1.0.0")
    check(len(result["mismatches"]) == 2, "two mismatches vs v1.0.0")
    check(not any(m["component"].endswith("llm-d-router") for m in result["mismatches"]), "aligned pin is not a mismatch")
    check(not any("latest" in c for c, v in pins), "non-version tag ignored")
    check(s.find_pins("") == [], "empty text -> no pins")
    check(s.normalize_version("1.0.0") == "v1.0.0", "expected version normalized")
    check(s.scan_text("llm-d-a:v1.0.0", "1.0.0")["mismatches"] == [], "bare expected matches v-prefixed pin")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "deploy.yaml"
        p.write_text(SAMPLE)
        fr = s.scan_file(p)
        check(len(fr["pins"]) == 3 and fr["file"] == str(p), "scan_file dedup + file field")
        check("LLMD_INFERENCE_VERSION" in s.format_text([fr]), "text report lists component")
        parsed = json.loads(json.dumps([fr]))
        check(len(parsed[0]["mismatches"]) == 2, "json report round-trips mismatches")
        check(s.main([str(p)]) == 1, "CLI exits 1 on mismatch")
    check(s.main([]) == 2, "CLI exits 2 without files")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
