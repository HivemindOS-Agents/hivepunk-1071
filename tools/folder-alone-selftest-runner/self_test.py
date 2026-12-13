#!/usr/bin/env python3
"""Self-test for runner.py. Run alone, no args, no network.

Builds fixture tool trees in temp dirs: a passing tool (which
asserts its cwd is its own folder), a failing tool, and a
sleeping tool, plus a folder with no self_test.py. Checks
discovery, per-tool results, timeout handling, rendering,
and CLI exit codes 0/1/2.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, "runner.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


PASSING = (
    "import os, sys\n"
    "here = os.path.dirname(os.path.abspath(__file__))\n"
    "assert os.path.abspath(os.getcwd()) == here, os.getcwd()\n"
    "print('fixture pass', os.path.basename(here))\n"
    "sys.exit(0)\n"
)
FAILING = "import sys\nprint('fixture boom')\nsys.exit(3)\n"
SLEEPING = "import time\nprint('sleeping', flush=True)\ntime.sleep(30)\n"


def build_tree(base):
    tools = os.path.join(base, "tools")
    for name, body in (("a-good", PASSING), ("b-bad", FAILING), ("c-slow", SLEEPING)):
        d = os.path.join(tools, name)
        os.makedirs(d)
        with open(os.path.join(d, "self_test.py"), "w", encoding="utf-8") as fh:
            fh.write(body)
    os.makedirs(os.path.join(tools, "d-notest"))  # no self_test.py: ignored
    # a stray self_test.py outside tools/* must not be discovered
    with open(os.path.join(tools, "self_test.py"), "w", encoding="utf-8") as fh:
        fh.write(FAILING)
    return tools


def cli(args, cwd):
    return subprocess.run([sys.executable, RUNNER] + args, capture_output=True, text=True, env=ENV, cwd=cwd)


with tempfile.TemporaryDirectory() as tmp:
    build_tree(tmp)
    found = runner.discover(tmp)
    check("discovery names sorted", [runner.tool_name(tmp, p) for p in found], ["a-good", "b-bad", "c-slow"])
    check("discovery paths end self_test.py", [p.name for p in found], ["self_test.py"] * 3)
    check("empty root discovers nothing", runner.discover(os.path.join(tmp, "nope")), [])

    results = runner.run_all(tmp, timeout=1)
    check("statuses in order", [r["status"] for r in results], ["pass", "fail", "timeout"])
    check("returncodes", [r["returncode"] for r in results], [0, 3, None])
    check("passing fixture saw own cwd", results[0]["output_tail"], ["fixture pass a-good"])
    check("failing fixture output captured", results[1]["output_tail"], ["fixture boom"])
    check("timeout error mentions seconds", "1" in (results[2]["error"] or ""), True)
    check("no pycache written", os.path.exists(os.path.join(tmp, "tools", "a-good", "__pycache__")), False)
    s = runner.summarize(results)
    check("summary counts", (s["total"], s["passed"], s["failed"], s["timeout"], s["error"], s["ok"]), (3, 1, 2, 1, 0, False))
    check("filter narrows", [r["tool"] for r in runner.run_all(tmp, timeout=5, filter_substr="a-good")], ["a-good"])
    check("filter no match", runner.run_all(tmp, timeout=5, filter_substr="zzz"), [])

    text = runner.render_text(results)
    check("text has PASS line", "PASS: a-good" in text, True)
    check("text has TIMEOUT line", "TIMEOUT: c-slow" in text, True)
    check("text has summary", "summary: 1/3 passed" in text, True)
    payload = json.loads(runner.render_json(results))
    check("json summary total", payload["summary"]["total"], 3)
    check("json tool statuses", [t["status"] for t in payload["tools"]], ["pass", "fail", "timeout"])
    check("json deterministic keys", sorted(payload.keys()), ["summary", "tools"])

    # CLI: all-pass tree exits 0
    with tempfile.TemporaryDirectory() as tmp2:
        d = os.path.join(tmp2, "tools", "only")
        os.makedirs(d)
        with open(os.path.join(d, "self_test.py"), "w", encoding="utf-8") as fh:
            fh.write(PASSING)
        p = cli(["--root", tmp2], cwd=tmp2)
        check("cli all-pass exit 0", p.returncode, 0)
        check("cli all-pass text", "PASS: only" in p.stdout and "summary: 1/1 passed" in p.stdout, True)
        p = cli(["--root=" + tmp2, "--format=json"], cwd=tmp2)
        check("cli json exit 0", p.returncode, 0)
        check("cli json ok", json.loads(p.stdout)["summary"]["ok"], True)
        p = cli(["--root", tmp2, "--list"], cwd=tmp2)
        check("cli --list", (p.returncode, p.stdout.strip()), (0, "only"))
        p = cli(["--root", tmp2, "--filter", "only"], cwd=tmp2)
        check("cli filter exit 0", p.returncode, 0)
        p = cli(["--root", tmp2, "--filter", "nope"], cwd=tmp2)
        check("cli filter-no-match exit 2", p.returncode, 2)

    # CLI: mixed tree exits 1, timeout respected
    p = cli(["--root", tmp, "--timeout", "1"], cwd=tmp)
    check("cli mixed exit 1", p.returncode, 1)
    check("cli mixed statuses present", all(w in p.stdout for w in ("PASS: a-good", "FAIL: b-bad", "TIMEOUT: c-slow")), True)
    p = cli(["--root", tmp, "--timeout=1", "--format", "json"], cwd=tmp)
    check("cli mixed json exit 1", p.returncode, 1)
    check("cli mixed json not ok", json.loads(p.stdout)["summary"]["ok"], False)

    # CLI: usage / empty errors exit 2
    empty = os.path.join(tmp, "empty")
    os.makedirs(empty)
    for args, label in [
        (["--root", empty], "no tools found"),
        (["--root", os.path.join(tmp, "missing-dir")], "missing root"),
        (["--root"], "missing root value"),
        (["--root="], "empty root value"),
        (["--timeout", "0", "--root", tmp], "zero timeout"),
        (["--timeout", "abc", "--root", tmp], "non-numeric timeout"),
        (["--format", "yaml", "--root", tmp], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
    ]:
        p = cli(args, cwd=tmp)
        check("cli %s exit 2" % label, p.returncode, 2)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
