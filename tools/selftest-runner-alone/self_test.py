#!/usr/bin/env python3
"""Fixture self-tests for run_selftest.py. No network. Exits 0 only if all pass."""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import run_selftest  # noqa: E402

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print("%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- " + str(detail)) if detail and not cond else ""))
    return bool(cond)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main():
    root = tempfile.mkdtemp(prefix="runner-fixtures-")
    try:
        # 1. Isolated passing run: fixture prints its cwd and the content
        # it saw while the copy still existed. run_tool deletes the copy
        # before returning, so parent must NOT assert os.path.isfile on
        # the (now-deleted) isolated temp path. Instead compare identity:
        # basename copied, cwd != source, and content seen by child ==
        # content of source fixture file.
        ok_src = os.path.join(root, "fixtures", "ok-tool")
        write(os.path.join(ok_src, "self_test.py"),
              "import os, sys\n"
              "print('CWD=' + os.getcwd())\n"
              "p = os.path.join(os.getcwd(), 'data.txt')\n"
              "print('HAS_DATA=' + str(os.path.isfile(p)))\n"
              "print('DATA=' + (open(p, encoding='utf-8').read().strip() if os.path.isfile(p) else ''))\n"
              "print('ISOLATED_OK')\n"
              "sys.exit(0)\n")
        write(os.path.join(ok_src, "data.txt"), "payload\n")
        source_data = read(os.path.join(ok_src, "data.txt")).strip()
        r = run_selftest.run_tool(ok_src, timeout=30)
        check("isolated run exits 0", r["exit_code"] == 0, r)
        check("isolated run stdout captured", "ISOLATED_OK" in r["stdout"], r["stdout"])
        cwd_line = [ln for ln in r["stdout"].splitlines() if ln.startswith("CWD=")]
        ran_cwd = cwd_line[0][4:] if cwd_line else ""
        data_line = [ln for ln in r["stdout"].splitlines() if ln.startswith("DATA=")]
        child_data = data_line[0][5:] if data_line else None
        check("ran in copy, not source folder", bool(ran_cwd) and os.path.normpath(ran_cwd) != os.path.normpath(ok_src), ran_cwd)
        check("ran in copy with same folder identity", bool(ran_cwd) and os.path.basename(os.path.normpath(ran_cwd)) == os.path.basename(os.path.normpath(ok_src)), ran_cwd)
        check("child saw data.txt in copy", "HAS_DATA=True" in r["stdout"], r["stdout"])
        check("child data content matches source fixture", child_data == source_data, (child_data, source_data))
        check("temp copy cleaned up", r["temp_dir"] is None)

        # 2. Failure exit propagation + stderr capture.
        bad_src = os.path.join(root, "fixtures", "bad-tool")
        write(os.path.join(bad_src, "self_test.py"),
              "import sys\nprint('about to fail')\nprint('boom-error', file=sys.stderr)\nsys.exit(3)\n")
        r = run_selftest.run_tool(bad_src, timeout=30, write_output=False)
        check("failure exit propagates (3)", r["exit_code"] == 3, r)
        check("failure stdout captured", "about to fail" in r["stdout"], r["stdout"])
        check("failure stderr captured", "boom-error" in r["stderr"], r["stderr"])
        check("no-write leaves no output file", not os.path.exists(os.path.join(bad_src, "SELFTEST_OUTPUT.md")))

        # 3. Missing-test handling.
        miss_src = os.path.join(root, "fixtures", "missing-tool")
        write(os.path.join(miss_src, "other.py"), "x = 1\n")
        r = run_selftest.run_tool(miss_src, timeout=30)
        check("missing test exits 2", r["exit_code"] == 2, r)
        check("missing test flagged", r["missing_test"] is True, r)
        check("missing test explains in stderr", "missing self_test.py" in r["stderr"], r["stderr"])
        check("missing test still writes output", os.path.isfile(r["output_path"]))

        # 4. No outside-folder dependency: sibling secret must be invisible.
        sib_src = os.path.join(root, "fixtures", "sibling-tool")
        write(os.path.join(root, "fixtures", "outside_secret.txt"), "TOPSECRET\n")
        write(os.path.join(sib_src, "self_test.py"),
              "import os, sys\n"
              "# Probe: sibling of the source folder, and parent of cwd.\n"
              "leaked = False\n"
              "for cand in [os.path.join(os.getcwd(), '..', 'outside_secret.txt'), os.path.join(os.getcwd(), 'outside_secret.txt')]:\n"
              "    if os.path.exists(cand): leaked = True\n"
              "print('LEAKED=' + str(leaked))\n"
              "sys.exit(1 if leaked else 0)\n")
        r = run_selftest.run_tool(sib_src, timeout=30, write_output=False)
        check("outside sibling secret invisible (exit 0)", r["exit_code"] == 0, r)
        check("outside probe reports no leak", "LEAKED=False" in r["stdout"], r["stdout"])

        # 5. Write-back contents.
        out_path = os.path.join(ok_src, "SELFTEST_OUTPUT.md")
        check("write-back file exists in original folder", os.path.isfile(out_path))
        with open(out_path, encoding="utf-8") as fh:
            md = fh.read()
        check("write-back names tool and exit code", "ok-tool" in md and "exit_code: 0" in md, md[:300])
        check("write-back contains stdout section", "ISOLATED_OK" in md and "## stdout" in md, md[:300])
        check("write-back contains stderr section", "## stderr" in md, md[:300])

        # 6. Name/path resolution for a plain tool name beside a tools/ dir.
        fake_tools = os.path.join(root, "tools")
        write(os.path.join(fake_tools, "named-tool", "self_test.py"), "print('NAMED')\n")
        found = run_selftest.find_tool_dir("named-tool", base_dir=os.path.join(fake_tools, "selftest-runner-alone"))
        check("find_tool_dir resolves plain name under tools/", found is not None and os.path.basename(os.path.normpath(found)) == "named-tool", found)
        check("find_tool_dir returns None for unknown", run_selftest.find_tool_dir("no-such-tool-xyz", base_dir=HERE) is None)
    finally:
        import shutil
        shutil.rmtree(root, ignore_errors=True)
    failed = [n for n, ok in CHECKS if not ok]
    if failed:
        print("self-test: %d of %d checks failed: %s" % (len(failed), len(CHECKS), ", ".join(failed)))
        return 1
    print("self-test: all checks passed (%d checks)" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
