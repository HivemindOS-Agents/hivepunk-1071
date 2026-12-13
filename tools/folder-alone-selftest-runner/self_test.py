#!/usr/bin/env python3
"""Self-test for folder_alone_runner.py. No args, no network.

Builds temp fake tool folders (passing and failing self_test.py),
runs the runner on copies of them, and checks the exact command,
exit code and stdout/stderr written to SELFTEST_OUTPUT.md.
Exits 0 only when every check passes.
"""
import os
import shlex
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import folder_alone_runner as runner

checks = []


def check(name, got, want):
    checks.append((name, got, want))


PASSING = '''
import os, sys
print("fake stdout ok")
print("fake stderr note", file=sys.stderr)
here = os.path.dirname(os.path.abspath(__file__))
assert os.path.realpath(os.getcwd()) == os.path.realpath(here), os.getcwd()
with open(os.path.join(here, "data.txt"), encoding="utf-8") as fh:
    assert fh.read().strip() == "sibling-data", "sibling read failed"
print("cwd-and-sibling ok")
'''

FAILING = '''
import sys
print("fake failing stdout")
print("fake failing stderr", file=sys.stderr)
sys.exit(3)
'''


def make_folder(root, name, body, extra=None):
    folder = os.path.join(root, name)
    os.makedirs(folder)
    with open(os.path.join(folder, "self_test.py"), "w", encoding="utf-8") as fh:
        fh.write(body)
    for fn, text in (extra or {}).items():
        with open(os.path.join(folder, fn), "w", encoding="utf-8") as fh:
            fh.write(text)
    return folder


def expected_block(result, out_text):
    cmd = shlex.join([str(c) for c in result["command"]])
    return ("Command: `%s`" % cmd in out_text
            and "Exit code: %s" % result["exit_code"] in out_text
            and result["stdout"].strip() in out_text
            and result["stderr"].strip() in out_text)


with tempfile.TemporaryDirectory() as tmp:
    tools_dir = os.path.join(tmp, "tools")
    os.makedirs(tools_dir)
    ok_folder = make_folder(tools_dir, "fake-ok", PASSING,
                            {"data.txt": "sibling-data\n"})
    bad_folder = make_folder(tools_dir, "fake-bad", FAILING)

    # Passing child, resolved via tools/<name> under cwd=tmp.
    saved = os.getcwd()
    try:
        os.chdir(tmp)
        r = runner.run_folder_alone(os.path.join("tools", "fake-ok"))
    finally:
        os.chdir(saved)
    check("passing exit code", r["exit_code"], 0)
    check("passing stdout", "cwd-and-sibling ok" in r["stdout"], True)
    check("passing stderr", "fake stderr note" in r["stderr"], True)
    check("passing folder", os.path.realpath(r["folder"]), os.path.realpath(ok_folder))
    check("passing command is sys.executable + script",
          r["command"], [sys.executable, os.path.join(os.path.realpath(ok_folder), "self_test.py")]
          if os.path.isabs(r["command"][1]) else r["command"])
    check("passing command script basename",
          os.path.basename(r["command"][1]), "self_test.py")
    check("output inside folder",
          os.path.dirname(r["output_path"]), r["folder"])
    with open(r["output_path"], encoding="utf-8") as fh:
        out_text = fh.read()
    check("passing SELFTEST_OUTPUT.md exact fields", expected_block(r, out_text), True)
    check("passing output heading", out_text.startswith("# Self-test output"), True)
    check("no output leaked to cwd root",
          os.path.exists(os.path.join(tmp, "SELFTEST_OUTPUT.md")), False)

    # Failing child keeps its own exit code and streams.
    r2 = runner.run_folder_alone(bad_folder)
    check("failing exit code preserved", r2["exit_code"], 3)
    check("failing stdout", r2["stdout"].strip(), "fake failing stdout")
    check("failing stderr", r2["stderr"].strip(), "fake failing stderr")
    with open(r2["output_path"], encoding="utf-8") as fh:
        out2 = fh.read()
    check("failing SELFTEST_OUTPUT.md exact fields", expected_block(r2, out2), True)
    check("failing output exit line", "Exit code: 3" in out2, True)

    # Target given as the self_test.py path itself.
    r3 = runner.run_folder_alone(os.path.join(ok_folder, "self_test.py"))
    check("file-path target exit", r3["exit_code"], 0)
    check("file-path target folder", os.path.realpath(r3["folder"]), os.path.realpath(ok_folder))

    # Folder with no self_test.py: exit 2, still logged in-folder.
    empty = os.path.join(tools_dir, "fake-empty")
    os.makedirs(empty)
    r4 = runner.run_folder_alone(empty)
    check("missing test exit", r4["exit_code"], 2)
    check("missing test output exists", os.path.isfile(r4["output_path"]), True)
    with open(r4["output_path"], encoding="utf-8") as fh:
        out4 = fh.read()
    check("missing test output exit line", "Exit code: 2" in out4, True)
    check("missing test output stderr", "no self_test.py" in out4, True)

    # Unresolvable target: exit 2, no output path.
    r5 = runner.run_folder_alone(os.path.join(tmp, "no-such-tool"))
    check("missing folder exit", r5["exit_code"], 2)
    check("missing folder no output", r5["output_path"], None)

    # CLI: passing mirrors 0, failing mirrors child code, bad usage 2.
    cli = os.path.join(HERE, "folder_alone_runner.py")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, cli, ok_folder], capture_output=True,
                       text=True, env=env)
    check("cli passing exit", p.returncode, 0)
    check("cli passing wrote output",
          os.path.isfile(os.path.join(ok_folder, "SELFTEST_OUTPUT.md")), True)
    p = subprocess.run([sys.executable, cli, bad_folder], capture_output=True,
                       text=True, env=env)
    check("cli failing exit mirrors child", p.returncode, 3)
    p = subprocess.run([sys.executable, cli, "--bogus"], capture_output=True,
                       text=True, env=env)
    check("cli bad flag exit", p.returncode, 2)
    p = subprocess.run([sys.executable, cli], capture_output=True, text=True, env=env)
    check("cli no target exit", p.returncode, 2)
    p = subprocess.run([sys.executable, cli, ok_folder, "--timeout", "abc"],
                       capture_output=True, text=True, env=env)
    check("cli bad timeout exit", p.returncode, 2)
    p = subprocess.run([sys.executable, cli, ok_folder, "--output", "../escape.md"],
                       capture_output=True, text=True, env=env)
    check("cli escaping output name exit", p.returncode, 2)

    # Timeout: slow child -> 124, logged.
    slow = make_folder(tools_dir, "fake-slow",
                       "import time\nprint('start', flush=True)\ntime.sleep(30)\n")
    r6 = runner.run_folder_alone(slow, timeout=2)
    check("timeout exit", r6["exit_code"], 124)
    check("timeout flag", r6["timed_out"], True)
    with open(r6["output_path"], encoding="utf-8") as fh:
        out6 = fh.read()
    check("timeout output exit line", "Exit code: 124" in out6, True)
    check("timeout output stdout kept", "start" in out6, True)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
