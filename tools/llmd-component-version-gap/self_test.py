#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp files only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import llmd_component_version_gap as g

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
    check("synthetic" in g.EXPECTED_SOURCE.lower(), "expected source states synthetic example")
    check(g.parse_components_text("gateway-api=1.2.0-example\n") == {"gateway-api": "1.2.0-example"}, "key=value parsed")
    check(g.parse_components_text('{"gateway-api": "1.2.0-example"}') == {"gateway-api": "1.2.0-example"}, "JSON object parsed")
    check(g.parse_components_text('[{"component": "gateway-api", "version": "1.2.0-example"}]') == {"gateway-api": "1.2.0-example"}, "JSON list parsed")
    check(g.parse_components_text("# comment\n\nnot a pair\n") == {}, "comments/prose ignored")
    check(g.parse_components_text("") == {}, "empty -> no components")
    check(bool(g._VERSION_RE.match("1.2.0-example")), "example version shape accepted")
    check(not g._VERSION_RE.match("not-a-version!"), "bad version shape rejected")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = td / "good.txt"
        good.write_text("gateway-api=1.2.0-example\ninference-scheduler=0.9.0-example\nllm-d-deployer=0.5.0-example\nmetrics-collector=2.0.0-example\n")
        gap = td / "gap.txt"
        gap.write_text("gateway-api=9.9.9\ninference-scheduler=banana\nextra-tool=1.0.0\n")
        missing = td / "nope.txt"
        rep = g.check_file(str(good))
        check(rep["verdict"] == "match" and len(rep["rows"]) == 4, "all-match fixture -> match verdict, 4 rows")
        check(all(r["status"] == "match" for r in rep["rows"]), "all rows match")
        check(all(r["source_file"] == str(good) and r["source_kind"] and r["expected_source"] for r in rep["rows"]), "every dataset row states its source")
        check([r["component"] for r in rep["rows"]] == sorted(r["component"] for r in rep["rows"]), "rows sorted deterministically")
        rep2 = g.check_file(str(gap))
        by = {r["component"]: r for r in rep2["rows"]}
        check(by["gateway-api"]["status"] == "mismatch", "different version -> mismatch")
        check(by["inference-scheduler"]["status"] == "unknown", "unparseable version -> unknown")
        check(by["extra-tool"]["status"] == "extra", "supplied-only -> extra")
        check(by["llm-d-deployer"]["status"] == "missing" and by["metrics-collector"]["status"] == "missing", "expected-only -> missing")
        check(rep2["verdict"] == "gap", "gap fixture verdict is gap")
        check(g.check_file(str(missing))["verdict"] == "unknown", "unreadable file -> unknown, no crash")
        check(g.main([str(good)]) == 0, "CLI exits 0 on match")
        check(g.main([str(gap)]) == 1, "CLI exits 1 on gap")
        check(g.main([str(missing)]) == 2, "CLI exits 2 on unreadable")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = g.main(["--dataset", str(gap)])
        lines = [json.loads(x) for x in buf.getvalue().splitlines() if x.strip()]
        check(rc == 1 and len(lines) == 6 and all("source_file" in r and "status" in r for r in lines), "--dataset emits JSONL rows with sources")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = g.main(["--json", str(good)])
        parsed = json.loads(buf.getvalue())
        check(rc == 0 and parsed["verdict"] == "match", "--json parses with verdict")
        exp = td / "exp.txt"
        exp.write_text("gateway-api=2.0.0\n")
        rep3 = g.check_file(str(gap), str(exp))
        check(rep3["rows"][0]["expected_source"].startswith("supplied expected file"), "supplied expected file stated per row")
    check(g.main([]) == 2, "CLI exits 2 without file")
    check(llmd_dataset_roundtrip(), "dataset rows round-trip through JSON parsing")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


def llmd_dataset_roundtrip():
    rows = g.build_rows({"gateway-api": "1.2.0-example"}, dict(g.EXPECTED_EXAMPLE),
                        {"file": "fixture", "kind": "test", "note": "self-test fixture"}, g.EXPECTED_SOURCE)
    again = [json.loads(line) for line in g.format_rows(rows).splitlines()]
    return again == rows and len(rows) == 4


if __name__ == "__main__":
    sys.exit(main())
