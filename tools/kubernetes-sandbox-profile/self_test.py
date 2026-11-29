#!/usr/bin/env python3
"""Offline self-test for sandbox_profile.py: no args, no network.

Imports the tool, runs it on inline sample profiles, compares
each verdict with what should come out, exits 0 only if all pass.
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import sandbox_profile as sp

CHECKS = 0
PASSED = 0
GOOD = {
    "apiVersion": "sandbox.example.io/v1",
    "kind": "SandboxProfile",
    "metadata": {"name": "demo", "namespace": "sandbox"},
    "spec": {
        "resources": {
            "requests": {"cpu": "250m", "memory": "256Mi"},
            "limits": {"cpu": "1", "memory": "1Gi"},
        },
        "imagePullPolicy": "IfNotPresent",
        "network": {"defaultEgress": "deny"},
        "security": {"readOnlyRootFilesystem": True},
    },
}


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def failing_names(result):
    return [c["name"] for c in result["checks"] if not c["ok"]]


def main():
    good = sp.verify_profile(copy.deepcopy(GOOD))
    check(good["ok"] is True, "locked-down sample profile passes")
    check(all(c["ok"] for c in good["checks"]), "all checks pass on good profile")
    check(len(good["checks"]) == 11, "good profile yields 11 checks")
    check(json.loads(json.dumps(good))["ok"] is True, "verdict survives JSON round-trip")

    bad = copy.deepcopy(GOOD)
    bad["spec"]["imagePullPolicy"] = "Always"
    bad["spec"]["network"]["defaultEgress"] = "allow"
    bad["spec"]["security"]["readOnlyRootFilesystem"] = False
    bad_result = sp.verify_profile(bad)
    check(bad_result["ok"] is False, "weakened profile fails")
    check(failing_names(bad_result) == ["imagePullPolicy_locked",
          "network_deny_by_default", "read_only_root_filesystem"],
          "exactly the weakened checks fail")

    over = copy.deepcopy(GOOD)
    over["spec"]["resources"]["limits"]["cpu"] = "100m"
    over_result = sp.verify_profile(over)
    check("cpu_limit_ge_request" in failing_names(over_result),
          "limit below request fails")
    check(over_result["ok"] is False, "over-limit profile fails overall")

    empty = sp.verify_profile({})
    check(empty["ok"] is False and "namespace" in failing_names(empty),
          "empty document fails on namespace and identity")
    check(sp.verify_profile([1, 2])["ok"] is False, "non-object document fails")
    check(sp.verify_profile(None)["checks"][0]["name"] == "document_is_object",
          "None document reports document_is_object")

    check(sp._parse_cpu("500m") == 0.5 and sp._parse_cpu("2") == 2.0,
          "cpu parsing handles millicores and cores")
    check(sp._parse_cpu("junk") is None, "cpu parsing rejects junk")
    check(sp._parse_mem("1Gi") == 1024 ** 3 and sp._parse_mem("512Mi") == 512 * 1024 ** 2,
          "memory parsing handles Gi and Mi")
    check(sp._parse_mem("junk") is None, "memory parsing rejects junk")
    check(sp._get(GOOD, "spec", "network", "defaultEgress") == "deny",
          "nested get walks the profile")
    check(sp._get(GOOD, "spec", "missing", "x") is None, "nested get returns None when absent")

    with tempfile.TemporaryDirectory() as td:
        good_path = Path(td) / "good.json"
        bad_path = Path(td) / "bad.txt"
        good_path.write_text(json.dumps(GOOD), encoding="utf-8")
        bad_path.write_text("{not json", encoding="utf-8")
        check(sp.main(["sandbox_profile.py", str(good_path)]) == 0,
              "CLI exits 0 on a valid profile file")
        check(sp.main(["sandbox_profile.py", str(bad_path)]) == 1,
              "CLI exits 1 on invalid JSON")
        check(sp.main(["sandbox_profile.py", str(Path(td) / "missing.json")]) == 1,
              "CLI exits 1 on a missing file")
        check(sp.main(["sandbox_profile.py"]) == 2, "CLI exits 2 without a path")

    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
