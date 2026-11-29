#!/usr/bin/env python3
"""Offline self-test for the Base v4 hooks index: no args, no network.

Imports validate.py, runs it on data/base_v4_hooks.json and on
inline copies with single deliberate breakages, compares each
verdict with what should come out, and exits 0 only when every
check passes. Nothing is fetched; the file is read from disk.
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import validate as v

CHECKS = 0
PASSED = 0
DATA = HERE / "data" / "base_v4_hooks.json"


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
    check(DATA.exists(), "sample data file exists at data/base_v4_hooks.json")
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    good = v.validate_index(doc)
    check(good["ok"] is True, "shipped index passes validation")
    check(all(c["ok"] for c in good["checks"]), "every check passes on shipped index")

    # Content checks: two rows, Base chain, both projects, 12 and 1 markets,
    # 1 bp fee tier, BaseScan source URLs.
    rows = doc["hooks"]
    check(doc["chain_id"] == 8453 and doc["chain"] == "base", "index is Base chain 8453")
    check(len(rows) == 2, "index holds exactly two hook rows")
    names = [r["project"] for r in rows]
    check("Aerodrome" in names and "LiquidFi" in names,
          "rows name Aerodrome and LiquidFi")
    by_project = {r["project"]: r for r in rows}
    check(by_project["Aerodrome"]["market_count"] == 12,
          "Aerodrome row lists 12 markets")
    check(by_project["Aerodrome"]["fee_tier_bp"] == 1,
          "Aerodrome row fee tier is 1 bp")
    check(by_project["LiquidFi"]["fee_tier_bp"] == 1,
          "LiquidFi row fee tier is 1 bp")
    check(all(r["chain_id"] == 8453 for r in rows), "every row is chain_id 8453")
    check(all(r["source_url"].startswith("https://") for r in rows),
          "every row source_url is https")
    check(all("basescan.org" in r["source_url"] for r in rows),
          "every row source_url points at a public explorer record")
    check(all(r["verified"] is False for r in rows),
          "every row is marked unverified (no network in build step)")

    # Deliberate breakages: each copy must fail, and only on the
    # fields that were broken.
    bad_chain = copy.deepcopy(doc)
    bad_chain["chain_id"] = 1
    check(v.validate_index(bad_chain)["ok"] is False, "wrong top-level chain fails")
    check("chain_id_is_base" in failing_names(v.validate_index(bad_chain)),
          "wrong top-level chain fails chain_id_is_base")

    bad_addr = copy.deepcopy(doc)
    bad_addr["hooks"][0]["hook_address"] = "0xnothex"
    r = v.validate_index(bad_addr)
    check(r["ok"] is False, "malformed hook address fails")
    check("hooks[0].hook_address_shape" in failing_names(r),
          "malformed hook address fails shape check")

    dup = copy.deepcopy(doc)
    dup["hooks"][1]["hook_address"] = dup["hooks"][0]["hook_address"]
    r = v.validate_index(dup)
    check("hooks[1].hook_address_unique" in failing_names(r),
          "duplicate hook address fails uniqueness")
    check("hooks[0].hook_address_unique" not in failing_names(r),
          "first occurrence of an address is not flagged")

    bad_url = copy.deepcopy(doc)
    bad_url["hooks"][0]["source_url"] = "basescan.org/no-scheme"
    r = v.validate_index(bad_url)
    check("hooks[0].source_url_shape" in failing_names(r),
          "source_url without http(s) scheme fails")

    bad_count = copy.deepcopy(doc)
    bad_count["hooks"][0]["market_count"] = 0
    check("hooks[0].market_count_positive" in failing_names(v.validate_index(bad_count)),
          "zero market_count fails")

    bad_fee = copy.deepcopy(doc)
    bad_fee["hooks"][0]["fee_tier_bp"] = -1
    check("hooks[0].fee_tier_bp_non_negative" in failing_names(v.validate_index(bad_fee)),
          "negative fee tier fails")

    bool_fee = copy.deepcopy(doc)
    bool_fee["hooks"][0]["fee_tier_bp"] = True
    check("hooks[0].fee_tier_bp_non_negative" in failing_names(v.validate_index(bool_fee)),
          "boolean is not accepted as a fee tier")

    missing = copy.deepcopy(doc)
    del missing["hooks"][0]["project"]
    r = v.validate_index(missing)
    check("hooks[0].project" in failing_names(r), "missing project field fails")
    check(r["ok"] is False, "row missing a field fails overall")

    empty_rows = copy.deepcopy(doc)
    empty_rows["hooks"] = []
    check("hooks_non_empty" in failing_names(v.validate_index(empty_rows)),
          "empty hooks list fails")

    not_list = copy.deepcopy(doc)
    not_list["hooks"] = {}
    r = v.validate_index(not_list)
    check("hooks_is_list" in failing_names(r), "non-list hooks fails")
    check(r["ok"] is False, "non-list hooks fails overall")

    check(v.validate_index([1, 2])["checks"][0]["name"] == "document_is_object",
          "non-object index reports document_is_object")
    check(v.validate_index(None)["ok"] is False, "None index fails")

    # CLI behaviour on real files, using temp files only.
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "ok.json"
        tmp.write_text(json.dumps(doc), encoding="utf-8")
        check(v.main(["validate.py", str(DATA)]) == 0, "CLI exits 0 on shipped index")
        check(v.main(["validate.py", str(tmp)]) == 0, "CLI exits 0 on a copy")
        bad = Path(td) / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        check(v.main(["validate.py", str(bad)]) == 1, "CLI exits 1 on invalid JSON")
        check(v.main(["validate.py", str(Path(td) / "missing.json")]) == 1,
              "CLI exits 1 on a missing file")
        check(v.main(["validate.py"]) == 2, "CLI exits 2 without a path")

    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
