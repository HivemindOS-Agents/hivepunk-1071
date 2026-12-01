#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp fixtures only."""
import json, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scan_llmd_pins as s
CHECKS = PASSED = 0
def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond: PASSED += 1; print("ok: %s" % label)
    else: print("FAIL: %s" % label)
def main():
    check(s.normalize("1.0.0") == "v1.0.0", "normalize adds v")
    check(s.normalize("v0.9.0") == "v0.9.0", "normalize keeps v")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "a.yaml").write_text("image: ghcr.io/llm-d/llm-d-router:v1.0.0\nimage: ghcr.io/llm-d/llm-d-cuda:v0.9.0\n", encoding="utf-8")
        (root / "b.env").write_text("LLMD_ROUTER_VERSION=v1.0.0\nLLMD_CUDA_VERSION=0.8.0\n", encoding="utf-8")
        (root / "c.txt").write_text("no pins here\n", encoding="utf-8")
        (root / "d.bin").write_bytes(b"\xff\xfe llm-d-router:v0.1.0")
        rep = s.scan(root)
        check(rep["expected"] == "v1.0.0", "default expected v1.0.0")
        check(rep["files_scanned"] == 3, "only text files scanned, binary skipped")
        check(rep["pin_count"] == 4, "four pins found")
        check(rep["mismatch_count"] == 2, "two mismatches vs v1.0.0")
        comps = {(p["component"].lower(), p["version"]) for p in rep["mismatches"]}
        check(("llm-d-cuda", "v0.9.0") in comps, "llm-d-cuda v0.9.0 mismatch")
        check(any(p["component"] == "LLMD_CUDA_VERSION" and p["version"] == "v0.8.0" for p in rep["mismatches"]), "env version mismatch")
        check(s.scan(root, "v0.9.0")["mismatch_count"] == 3, "custom expected changes mismatch count")
        check(s.main([str(root)]) == 1, "CLI exit 1 when mismatches")
        check(s.main([str(root), "--json"]) == 1, "CLI --json exit 1")
        check(s.main([str(root / "c.txt")]) == 0, "CLI exit 0 when no pins")
        check(s.main([str(root / "missing")]) == 2, "CLI exit 2 on missing path")
        check("mismatches: 2" in s.format_text(rep), "text format reports count")
        check(json.loads(json.dumps(rep))["pin_count"] == 4, "report is JSON-serializable")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1
if __name__ == "__main__":
    sys.exit(main())
