#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifacts_manifest_check as a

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


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = a.main(args)
    return rc, buf.getvalue()


def make_tool(root, name, required=a.REQUIRED_FILES):
    folder = root / "tools" / name
    folder.mkdir(parents=True)
    for req in required:
        (folder / req).write_text("x\n", encoding="utf-8")
    return folder


def types(result):
    return [f["type"] for f in result["findings"]]


def line_of(result, ftype):
    for f in result["findings"]:
        if f["type"] == ftype:
            return f["line"]
    return None


def main():
    check(a.REQUIRED_FILES == ("self_test.py", "README.md", "GOAL.md"), "required files constant")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        make_tool(root, "good")
        make_tool(root, "incomplete", required=("self_test.py",))
        (root / "notes.md").write_text("notes\n", encoding="utf-8")
        clean = root / "ARTIFACTS.md"
        clean_text = "# ARTIFACTS\n\n- `tools/good/` done\n- [notes](notes.md)\n- `tools/good/README.md`\n- external [site](https://example.com/x) and [mail](mailto:a@b.c) and [frag](#top)\n"
        clean.write_text(clean_text, encoding="utf-8")
        r = a.check_file(str(clean))
        check(r["ok"] is True and r["error"] is None and r["finding_count"] == 0, "clean manifest ok")
        check("ok:" in a.format_result(r), "clean message")
        rc, out = cli([str(clean)])
        check(rc == 0 and "ok:" in out, "CLI clean exits 0")
        rc, out = cli(["--json", str(clean)])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["findings"] == [], "CLI --json clean parses")
        # Missing required files
        bad = root / "bad.md"
        bad.write_text("# A\n\n- tools/incomplete/ entry\n", encoding="utf-8")
        r = a.check_file(str(bad))
        check(r["ok"] is False and types(r) == ["missing_required_file", "missing_required_file"], "incomplete tool folder flags two missing files")
        check(line_of(r, "missing_required_file") == 3, "missing file finding has file line 3")
        check(any("README.md" in f["detail"] for f in r["findings"]) and any("GOAL.md" in f["detail"] for f in r["findings"]), "missing file details name files")
        # Missing folder
        ghost = root / "ghost.md"
        ghost.write_text("- tools/ghost/\n", encoding="utf-8")
        r = a.check_file(str(ghost))
        check(types(r) == ["missing_tool_folder"], "missing tool folder flagged once")
        # UNRUN marker
        unrun = root / "unrun.md"
        unrun.write_text("Status: UNRUN\n- tools/good/\n", encoding="utf-8")
        r = a.check_file(str(unrun))
        check(types(r) == ["unrun_marker"] and line_of(r, "unrun_marker") == 1, "UNRUN marker flagged at line 1")
        # Broken Markdown link
        broken = root / "broken.md"
        broken.write_text("[gone](no/such.md) and [ok](notes.md)\n", encoding="utf-8")
        r = a.check_file(str(broken))
        check(types(r) == ["broken_local_path"] and "no/such.md" in r["findings"][0]["detail"], "broken Markdown link flagged")
        # Broken backtick path
        bt = root / "bt.md"
        bt.write_text("See `tools/good/missing.py` and `tools/good/README.md`\n", encoding="utf-8")
        r = a.check_file(str(bt))
        check(types(r) == ["broken_local_path"], "broken backtick path flagged, existing one not")
        # Duplicate refs on one line are reported once
        dup = root / "dup.md"
        dup.write_text("- tools/ghost/ and tools/ghost/ again\n", encoding="utf-8")
        r = a.check_file(str(dup))
        check(types(r) == ["missing_tool_folder"], "duplicate tool ref on a line reported once")
        # Library check_text with explicit base
        r = a.check_text("- tools/good/\n", root, source="mem")
        check(r["ok"] is True and r["file"] == "mem", "check_text clean with explicit base")
        r = a.check_text("UNRUN\n", root)
        check(r["ok"] is False and r["finding_count"] == 1, "check_text flags UNRUN")
        try:
            a.check_text(None, root)
            check(False, "check_text None raises ValueError")
        except ValueError:
            check(True, "check_text None raises ValueError")
        # Read errors
        rc, out = cli([str(root / "missing.md")])
        check(rc == 1 and "error:" in out and "unreadable" in out, "CLI missing file exits 1")
        rc, out = cli([str(root)])
        check(rc == 1 and "error:" in out, "CLI directory exits 1")
        binp = root / "bin.md"
        binp.write_bytes(b"\xff\xfe")
        r = a.check_file(str(binp))
        check(r["ok"] is False and r["error"] is not None, "invalid UTF-8 error")
        rc, out = cli(["--json", str(bad)])
        data = json.loads(out)
        check(rc == 1 and data["ok"] is False and data["finding_count"] == 2, "CLI --json findings parse and exit 1")
        rc, out = cli([str(bad)])
        check(rc == 1 and "bad.md:3: missing_required_file:" in out, "CLI prints file:line findings")
        # Usage
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without path")
        rc, out = cli([str(clean), str(bad)])
        check(rc == 2, "CLI exits 2 with two paths")
        rc, out = cli(["--bogus", str(clean)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
