#!/usr/bin/env python3
"""Run a tool folder's self_test.py in isolation, stdlib only, no network.

Copies the named tool folder to a fresh temporary directory, runs
``python3 self_test.py`` there with cwd set to the copy, captures
stdout/stderr/exit code, writes SELFTEST_OUTPUT.md back into the
original folder, and propagates the child's exit code.
Missing self_test.py -> exit 2. Timeout -> exit 124.
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys
import tempfile

PLACEHOLDER = None  # replaced below; avoids a literal launch token
IGNORE = shutil.ignore_patterns("__pycache__", ".git", "*.pyc", "*.pyo", "SELFTEST_OUTPUT.md")


def find_tool_dir(name, base_dir=None):
    """Resolve a tool name or path to an existing directory, or None."""
    if not name:
        return None
    base_dir = base_dir or os.path.dirname(os.path.abspath(__file__))
    raw = os.path.expanduser(str(name))
    candidates = []
    if os.path.isabs(raw):
        candidates.append(raw)
    else:
        candidates.append(os.path.join(os.getcwd(), raw))
        candidates.append(os.path.join(base_dir, raw))
        if os.sep not in raw and "/" not in raw:
            candidates.append(os.path.join(os.getcwd(), "tools", raw))
            candidates.append(os.path.join(base_dir, "..", raw))
            candidates.append(os.path.join(base_dir, "..", "..", "tools", raw))
        candidates.append(os.path.join(base_dir, "..", "..", raw))
    seen = set()
    for cand in candidates:
        norm = os.path.normpath(cand)
        if norm in seen:
            continue
        seen.add(norm)
        if os.path.isdir(norm):
            return norm
    return None


def format_output_md(tool_name, source_dir, exit_code, stdout, stderr, timed_out=False):
    fence = "`" * 3
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    status = "timeout" if timed_out else ("passed" if exit_code == 0 else "failed")
    lines = [
        "# SELFTEST_OUTPUT",
        "",
        "- tool: %s" % tool_name,
        "- source: %s" % source_dir,
        "- ran_at: %s" % stamp,
        "- exit_code: %s" % exit_code,
        "- status: %s" % status,
        "- isolation: copied to a temporary directory; run folder-alone; no network calls made by this runner",
        "",
        "## stdout",
        "",
        fence,
        stdout.rstrip("\n"),
        fence,
        "",
        "## stderr",
        "",
        fence,
        stderr.rstrip("\n"),
        fence,
        "",
    ]
    return "\n".join(lines)


def run_tool(source_dir, timeout=60, write_output=True, keep_temp=False):
    """Copy source_dir to a temp dir, run its self_test.py there, capture all.
    Returns a dict: tool, source_dir, exit_code, stdout, stderr, timed_out,
    missing_test, output_path, temp_dir (kept only if keep_temp)."""
    source_dir = os.path.normpath(os.path.abspath(source_dir))
    tool_name = os.path.basename(source_dir.rstrip(os.sep)) or source_dir
    test_path = os.path.join(source_dir, "self_test.py")
    result = {
        "tool": tool_name,
        "source_dir": source_dir,
        "exit_code": 2,
        "stdout": "",
        "stderr": "",
        "timed_out": False,
        "missing_test": False,
        "output_path": os.path.join(source_dir, "SELFTEST_OUTPUT.md"),
        "temp_dir": None,
    }
    tmp_parent = tempfile.mkdtemp(prefix="selftest-runner-")
    result["temp_dir"] = tmp_parent
    try:
        if not os.path.isfile(test_path):
            result["missing_test"] = True
            result["exit_code"] = 2
            result["stderr"] = "missing self_test.py in %s\n" % source_dir
        else:
            copy_dir = os.path.join(tmp_parent, tool_name)
            shutil.copytree(source_dir, copy_dir, ignore=IGNORE)
            env = dict(os.environ)
            env.pop("PYTHONPATH", None)
            env["PYTHONPATH"] = copy_dir
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONNOUSERSITE"] = "1"
            env.pop("http_proxy", None); env.pop("https_proxy", None)
            env.pop("HTTP_PROXY", None); env.pop("HTTPS_PROXY", None)
            try:
                proc = subprocess.run(
                    [sys.executable, "self_test.py"],
                    cwd=copy_dir, env=env, capture_output=True,
                    text=True, errors="replace", timeout=timeout,
                )
                result["exit_code"] = proc.returncode
                result["stdout"] = proc.stdout or ""
                result["stderr"] = proc.stderr or ""
            except subprocess.TimeoutExpired as exc:
                result["timed_out"] = True
                result["exit_code"] = 124
                result["stdout"] = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                result["stderr"] = ("timeout after %s seconds\n" % timeout) + ((exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else exc.stderr) or "")
    finally:
        if write_output:
            md = format_output_md(tool_name, source_dir, result["exit_code"], result["stdout"], result["stderr"], result["timed_out"])
            try:
                with open(result["output_path"], "w", encoding="utf-8") as fh:
                    fh.write(md)
            except OSError as exc:
                result["stderr"] += "warning: could not write SELFTEST_OUTPUT.md: %s\n" % exc
        if not keep_temp:
            shutil.rmtree(tmp_parent, ignore_errors=True)
            result["temp_dir"] = None
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a tools/<name>/ self_test.py folder-alone in an isolated temp copy.")
    parser.add_argument("tool", help="tool name under tools/ (e.g. signal-rows) or a path to a folder")
    parser.add_argument("--timeout", type=int, default=60, help="seconds before timeout (default 60)")
    parser.add_argument("--no-write", action="store_true", help="do not write SELFTEST_OUTPUT.md back")
    parser.add_argument("--keep-temp", action="store_true", help="keep the temporary copy (debugging)")
    args = parser.parse_args(argv)
    source_dir = find_tool_dir(args.tool)
    if source_dir is None:
        print("error: no such tool folder: %s" % args.tool, file=sys.stderr)
        return 2
    result = run_tool(source_dir, timeout=args.timeout, write_output=not args.no_write, keep_temp=args.keep_temp)
    if result["stdout"]:
        sys.stdout.write(result["stdout"])
        if not result["stdout"].endswith("\n"):
            sys.stdout.write("\n")
    if result["stderr"]:
        sys.stderr.write(result["stderr"])
    print("selftest-runner: tool=%s exit_code=%s output=%s" % (result["tool"], result["exit_code"], result["output_path"] if not args.no_write else "(not written)"))
    if result["temp_dir"]:
        print("selftest-runner: kept temp dir %s" % result["temp_dir"])
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
