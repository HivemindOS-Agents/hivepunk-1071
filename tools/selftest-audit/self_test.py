#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp dirs only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit_selftests as a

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


def make_tool(root, name, files):
    d = Path(root) / name
    d.mkdir(parents=True)
    for fname in files:
        (d / fname).write_text("fixture\n")
    return d


def by_name(report):
    return {t["name"]: t for t in report["tools"]}


def main():
    check(a.REQUIRED == ("GOAL.md", "README.md", "self_test.py"), "required trio is GOAL/README/self_test.py")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "tools"
        root.mkdir()
        (root / "notes.txt").write_text("not a tool\n")
        full = make_tool(root, "tool-full", ["GOAL.md", "README.md", "self_test.py", "ARTIFACTS.md", "tool.py"])
        make_tool(root, "tool-selftest-output", ["GOAL.md", "README.md", "self_test.py", "SELFTEST_OUTPUT.md"])
        make_tool(root, "tool-partial", ["GOAL.md"])
        make_tool(root, "tool-empty", [])
        make_tool(root, "tool-sh", ["GOAL.md", "README.md", "self_test.sh", "ARTIFACTS.txt"])
        report, errors = a.inventory([str(root)])
        tools = by_name(report)
        check(errors == [], "no errors for a readable root")
        check(report["total"] == 5, "root inventory finds 5 tool folders, ignores loose files")
        check(sorted(tools) == ["tool-empty", "tool-full", "tool-partial", "tool-selftest-output", "tool-sh"], "tool names inventoried by folder")
        check(tools["tool-full"]["complete"] is True and tools["tool-full"]["missing"] == [], "full tool is complete")
        check(tools["tool-full"]["present"] == {"GOAL.md": True, "README.md": True, "self_test.py": True}, "full tool present map")
        check(tools["tool-full"]["artifacts_present"] == ["ARTIFACTS.md"], "ARTIFACTS.md counts as artifacts record")
        check(tools["tool-full"]["python_files"] == ["self_test.py", "tool.py"], "python files listed")
        check(tools["tool-selftest-output"]["complete"] is True, "SELFTEST_OUTPUT.md counts as artifacts record")
        check(tools["tool-partial"]["missing"] == ["README.md", "self_test.py", "ARTIFACTS/SELFTEST record"], "partial tool missing list")
        check(tools["tool-empty"]["complete"] is False, "empty folder is incomplete")
        check("GOAL.md" in tools["tool-empty"]["missing"], "empty folder missing GOAL.md")
        check(tools["tool-sh"]["present"]["self_test.py"] is False, "self_test.sh does not count as self_test.py")
        check(tools["tool-sh"]["other_self_tests"] == ["self_test.sh"], "other self-test variant reported")
        check(tools["tool-sh"]["complete"] is False, "sh-only tool incomplete")
        check(report["complete"] == 2 and report["incomplete"] == 3, "summary counts complete/incomplete")
        one, err1 = a.inventory([str(full)])
        check(err1 == [] and one["total"] == 1 and one["tools"][0]["name"] == "tool-full", "single tool folder inventoried directly")
        missing_path = Path(td) / "nope"
        bad, err2 = a.inventory([str(missing_path)])
        check(bad["total"] == 0 and len(err2) == 1, "missing path is an error, not a silent skip")
        notdir, err3 = a.inventory([str(root / "notes.txt")])
        check(notdir["total"] == 0 and len(err3) == 1, "file path is an error")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = a.main([str(root)])
        out = buf.getvalue()
        check(rc == 1, "CLI exits 1 when any tool incomplete")
        check("tool-full: complete" in out and "tool-partial: INCOMPLETE" in out, "text report shows per-tool status")
        check("README.md: MISSING" in out, "text report shows missing items")
        check("total: 5 complete: 2 incomplete: 3" in out, "text report shows summary")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = a.main(["--json", str(full)])
        parsed = json.loads(buf.getvalue())
        check(rc == 0 and parsed["complete"] == 1, "--json parses, CLI exits 0 when all complete")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = a.main([str(missing_path)])
        check(rc == 2, "CLI exits 2 on unreadable/missing path")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = a.main([str(root), str(full)])
        check(rc == 1 and json.dumps(rc) == "1", "duplicate supplied folders not double-counted in exit logic")
    try:
        a.main([])
        usage_rc = None
    except SystemExit as exc:
        usage_rc = exc.code
    check(usage_rc == 2, "CLI exits 2 with no paths")
    txt = a.format_report(a.inventory([str(HERE)])[0])
    check(HERE.name in txt, "text report names the audited folder")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
