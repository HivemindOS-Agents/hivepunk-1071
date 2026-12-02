#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp files only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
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


KSERVE = """# KServe pins (fixture)
llm-d-router: v1.0.0
llm-d-inference: v0.3.0
gateway-api: v1.2.0
"""

LLMD = """# llm-d pins (fixture)
router_image: ghcr.io/llm-d/llm-d-router:v1.0.0
inference: ghcr.io/llm-d/llm-d-inference:v0.4.0
only-llmd: v2.0.0
"""


def main():
    check(s.normalise_component("ghcr.io/llm-d/llm-d-router") == "llm-d-router", "image repo normalises to final segment")
    check(s.normalise_component("llm-d-router_VERSION") == "llm-d-router", "_VERSION suffix stripped")
    check(s.normalise_component("router-image") == "router", "-image suffix stripped")
    k = s.parse_pins(KSERVE)
    check(k == {"llm-d-router": "v1.0.0", "llm-d-inference": "v0.3.0", "gateway-api": "v1.2.0"}, "YAML-style pins parsed")
    l = s.parse_pins(LLMD)
    check(l.get("llm-d-router") == "v1.0.0", "image reference pin parsed")
    check(l.get("llm-d-inference") == "v0.4.0", "second image pin parsed")
    check(l.get("only-llmd") == "v2.0.0", "plain key pin parsed and not dropped as generic")
    check(s.parse_pins('{"name": "llm-d-router", "version": "v1.0.0"}') == {"llm-d-router": "v1.0.0"}, "JSON name/version parsed")
    check(s.parse_pins('{"llm-d-router": "v9.9.9"}') == {"llm-d-router": "v9.9.9"}, "JSON key/value parsed")
    check(s.parse_pins("ghcr.io/x/y@sha256:" + "a" * 64).get("y") == "sha256:" + "a" * 64, "digest pin parsed")
    check(s.parse_pins("") == {}, "empty text -> no pins")
    check(s.parse_pins("no pins here\njust prose\n") == {}, "prose -> no pins, no crash")
    rep = s.compare_pins(k, l, left_label="kserve", right_label="llm-d")
    by_comp = {m["component"]: m for m in rep["mismatches"]}
    check(rep["mismatch_count"] == 3, "mismatch count covers different + both only-in-one")
    check(by_comp["llm-d-inference"]["type"] == "different", "different version flagged")
    check(by_comp["llm-d-inference"]["llm-d"] == "v0.4.0", "different pin shows llm-d version")
    check(by_comp["gateway-api"]["type"] == "only_in_kserve", "kserve-only pin flagged")
    check(by_comp["only-llmd"]["type"] == "only_in_llm-d", "llm-d-only pin flagged")
    check("llm-d-router" not in by_comp, "matching pin is not a mismatch")
    same = s.compare_pins(k, dict(k), left_label="kserve", right_label="llm-d")
    check(same["mismatch_count"] == 0, "identical sources -> no mismatches")
    exp = s.compare_to_expected(k, "v1.0.0")
    check(exp["mismatch_count"] == 2, "--expected mode flags non-matching pins")
    check("mismatches: 3" in s.format_report(rep), "text report shows mismatch count")
    check("llm-d-inference" in s.format_report(rep), "text report names mismatching component")
    with tempfile.TemporaryDirectory() as td:
        kf = Path(td) / "kserve.txt"
        kf.write_text(KSERVE)
        lf = Path(td) / "llmd.txt"
        lf.write_text(LLMD)
        sf = Path(td) / "same.txt"
        sf.write_text(KSERVE)
        missing = Path(td) / "nope.txt"
        check(s.main([str(kf), str(lf)]) == 1, "CLI exits 1 on mismatch")
        check(s.main([str(kf), str(sf)]) == 0, "CLI exits 0 when sources match")
        check(s.main([str(missing), str(lf)]) == 2, "CLI exits 2 on unreadable file")
        check(s.main(["--expected", "v1.0.0", str(kf)]) == 1, "CLI --expected exits 1 on mismatch")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = s.main(["--json", str(kf), str(lf)])
        parsed = json.loads(buf.getvalue())
        check(rc == 1 and parsed["mismatch_count"] == 3, "--json output parses with mismatch count")
    check(s.main([]) == 2, "CLI exits 2 without files")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
