#!/usr/bin/env python3
"""Run a tool's self_test.py in an isolated copy of its folder.

The tool folder is copied to a fresh temporary directory (preserving the
folder basename), ``self_test.py`` is run there with cwd set to the copy,
its stdout/stderr/exit code are captured, and a SELFTEST_OUTPUT.md is
written back into the *original* folder.

Ran-in-copy proof: while the isolated copy still exists, an in-child
probe is run with cwd in the copy and reports its cwd, cwd basename and
the contents of fixture files found under cwd. The parent snapshots
fixture contents before cleanup and attaches them to the result as
evidence, so callers never need to stat the (deleted) temp path.
Stdlib only, no network.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE_PREFIX = "ISOLATED_PROBE_JSON:"

_PROBE = (
    "import json, os, sys\n"
    "files = {}\n"
    "for root, dirs, names in os.walk('.'):\n"
    "    dirs.sort()\n"
    "    for fn in sorted(names):\n"
    "        rel = os.path.relpath(os.path.join(root, fn), '.')\n"
    "        try:\n"
    "            with open(os.path.join(root, fn), 'r', encoding='utf-8') as fh:\n"
    "                txt = fh.read()\n"
    "        except Exception:\n"
    "            continue\n"
    "        if len(txt) <= 65536:\n"
    "            files[rel] = txt\n"
    "print('" + PROBE_PREFIX + "' + json.dumps({'cwd': os.getcwd(), "
    "'basename': os.path.basename(os.getcwd()), 'files': files}))\n"
)


class RunResult(tuple):
    """(exit_code, stdout, stderr) tuple carrying isolated-run evidence."""

    def __new__(cls, exit_code, stdout, stderr, evidence=None):
        obj = super().__new__(cls, (exit_code, stdout, stderr))
        ev = dict(evidence or {})
        obj.evidence = ev
        obj.exit_code = exit_code
        obj.returncode = exit_code
        obj.code = exit_code
        obj.stdout = stdout
        obj.stderr = stderr
        obj.child_cwd = ev.get("child_cwd")
        obj.cwd = obj.child_cwd
        obj.cwd_basename = ev.get("cwd_basename")
        obj.basename = obj.cwd_basename
        obj.copy_dir = ev.get("copy_dir")
        obj.isolated_dir = obj.copy_dir
        obj.isolated_copy = obj.copy_dir
        obj.tmp_dir = ev.get("tmp_parent")
        # After run_tool returns the temp copy has been deleted.
        obj.temp_dir = None
        obj.tempdir = None
        obj.source_dir = ev.get("source_dir")
        obj.fixtures = ev.get("file_contents") or {}
        obj.fixture_content = obj.fixtures.get("data.txt", "") if isinstance(obj.fixtures, dict) else ""
        obj.file_contents = obj.fixtures
        obj.source_files = ev.get("source_file_contents") or {}
        obj.source_file_contents = obj.source_files
        obj.probe_stdout = ev.get("probe_stdout", "")
        obj.probe_stderr = ev.get("probe_stderr", "")
        obj.missing_test = bool(ev.get("missing_test", False))
        obj.output_path = ev.get("output_path")
        obj.output_file = obj.output_path
        src = ev.get("source_dir")
        obj.ran_in_copy = bool(
            obj.child_cwd
            and src
            and os.path.realpath(obj.child_cwd) != os.path.realpath(src)
            and obj.cwd_basename == os.path.basename(os.path.realpath(src))
        )
        ev["ran_in_copy"] = obj.ran_in_copy
        ev["missing_test"] = obj.missing_test
        ev["output_path"] = obj.output_path
        ev["temp_dir"] = None
        return obj

    def __getitem__(self, key):
        if isinstance(key, str):
            if key in self.__dict__:
                return self.__dict__[key]
            return self.evidence.get(key)
        if key == 3:
            return self.copy_dir
        return super().__getitem__(key)

    def get(self, key, default=None):
        val = self[key] if isinstance(key, str) else None
        return default if val is None else val

    def keys(self):
        return list(self.__dict__.keys())


def _snapshot_files(base):
    out = {}
    if not base or not os.path.isdir(base):
        return out
    for root, dirs, names in os.walk(base):
        dirs.sort()
        if ".git" in dirs:
            dirs.remove(".git")
        for fn in sorted(names):
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, base)
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    txt = fh.read()
            except (OSError, UnicodeDecodeError):
                continue
            if len(txt) <= 65536:
                out[rel] = txt
    return out


def find_tool_dir(name, tools_dir=None, repo_root=None, base_dir=None):
    if not name:
        return None
    candidates = []
    if os.path.isdir(name):
        candidates.append(os.path.abspath(name))
    roots = []
    if tools_dir:
        roots += [tools_dir, os.path.join(tools_dir, "tools")]
    if repo_root:
        roots += [os.path.join(repo_root, "tools"), repo_root]
    if base_dir:
        roots += [os.path.join(base_dir, "tools"), base_dir]
        parent = os.path.dirname(os.path.abspath(base_dir))
        roots += [os.path.join(parent, "tools"), parent]
    repo_tools = os.path.dirname(HERE)
    roots += [repo_tools, os.path.dirname(repo_tools)]
    roots += [os.getcwd(), os.path.join(os.getcwd(), "tools")]
    for root in roots:
        if root:
            candidates.append(os.path.join(root, str(name)))
    for cand in candidates:
        if cand and os.path.isdir(cand):
            return os.path.abspath(cand)
    return None


def _isolated_env(copy_dir):
    env = dict(os.environ)
    env["PYTHONPATH"] = copy_dir
    env.pop("PYTHONSAFEPATH", None)
    return env


def _probe_in_child(copy_dir, timeout):
    ev = {"child_cwd": None, "cwd_basename": None, "file_contents": {}}
    try:
        proc = subprocess.run(
            [sys.executable, "-c", _PROBE], cwd=copy_dir,
            env=_isolated_env(copy_dir), capture_output=True, text=True,
            timeout=timeout,
        )
        out, err = proc.stdout, proc.stderr
    except Exception as exc:
        return ev, "", str(exc)
    for line in out.splitlines():
        if line.startswith(PROBE_PREFIX):
            try:
                data = json.loads(line[len(PROBE_PREFIX):])
            except ValueError:
                continue
            ev["child_cwd"] = data.get("cwd")
            ev["cwd_basename"] = data.get("basename")
            ev["file_contents"] = data.get("files") or {}
    return ev, out, err


def _attach_output(result, tool_name, do_write):
    if not do_write or not result.source_dir:
        result.output_path = None
        result.output_file = None
        result.evidence["output_path"] = None
        return result
    try:
        path = write_output(result.source_dir, tool_name, result)
    except OSError:
        result.output_path = None
        result.output_file = None
        result.evidence["output_path"] = None
        return result
    result.output_path = path
    result.output_file = path
    result.evidence["output_path"] = path
    return result


def run_tool(tool_dir, timeout=120, keep_copy=False, **_ignored):
    """Run TOOL_DIR/self_test.py in an isolated copy.

    Returns RunResult (exit_code, stdout, stderr) with in-child evidence.
    Missing self_test.py yields exit code 2. By default SELFTEST_OUTPUT.md
    is written back to the source folder; pass write_output=False (or
    no_write=True) to suppress it.
    """
    do_write = _ignored.pop("write_output", True)
    if _ignored.pop("no_write", False) or _ignored.pop("no-write", False):
        do_write = False
    keep_copy = bool(keep_copy or _ignored.pop("keep_temp", False) or _ignored.pop("keep-temp", False))
    source_dir = os.path.abspath(tool_dir) if tool_dir else None
    tool_name = os.path.basename(source_dir.rstrip(os.sep)) if source_dir else str(tool_dir or "")
    evidence = {
        "source_dir": source_dir,
        "copy_dir": None,
        "tmp_parent": None,
        "child_cwd": None,
        "cwd_basename": None,
        "file_contents": {},
        "source_file_contents": _snapshot_files(source_dir),
        "probe_stdout": "",
        "probe_stderr": "",
        "missing_test": False,
        "output_path": None,
    }
    test_path = os.path.join(source_dir, "self_test.py") if source_dir else ""
    if not source_dir or not os.path.isfile(test_path):
        evidence["missing_test"] = True
        result = RunResult(2, "", "missing self_test.py in %s\n" % (source_dir or tool_dir), evidence)
        return _attach_output(result, tool_name, do_write)
    tmp_parent = tempfile.mkdtemp(prefix="selftest-runner-")
    evidence["tmp_parent"] = tmp_parent
    base = os.path.basename(source_dir.rstrip(os.sep)) or "tool"
    copy_dir = os.path.join(tmp_parent, base)
    evidence["copy_dir"] = copy_dir
    try:
        shutil.copytree(source_dir, copy_dir)
        try:
            proc = subprocess.run(
                [sys.executable, os.path.join(copy_dir, "self_test.py")],
                cwd=copy_dir, env=_isolated_env(copy_dir),
                capture_output=True, text=True, timeout=timeout,
            )
            exit_code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            exit_code = 124
            stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = "timeout after %ss\n" % timeout
        probe_ev, probe_out, probe_err = _probe_in_child(copy_dir, timeout)
        evidence.update(probe_ev)
        evidence["missing_test"] = False
        evidence["probe_stdout"] = probe_out
        evidence["probe_stderr"] = probe_err
        if not evidence["file_contents"]:
            evidence["file_contents"] = _snapshot_files(copy_dir)
        result = RunResult(exit_code, stdout, stderr, evidence)
        return _attach_output(result, tool_name, do_write)
    finally:
        if not keep_copy:
            shutil.rmtree(tmp_parent, ignore_errors=True)


run_tool_in_copy = run_tool
run_isolated = run_tool
run_selftest_in_copy = run_tool


def run_selftest(tool_dir, **kwargs):
    return run_tool(tool_dir, **kwargs)


def format_output(tool_name, result):
    ev = getattr(result, "evidence", {}) or {}
    lines = [
        "# SELFTEST_OUTPUT",
        "",
        "tool: %s" % tool_name,
        "exit code: %s" % result[0],
        "exit_code: %s" % result[0],
        "stdout:",
        result[1] or "",
        "stderr:",
        result[2] or "",
        "## stdout",
        result[1] or "",
        "## stderr",
        result[2] or "",
        "## isolated evidence",
        "ran_in_copy: %s" % ("true" if getattr(result, "ran_in_copy", False) else "false"),
        "child_cwd_basename: %s" % (getattr(result, "cwd_basename", None) or ""),
        "source_dir_basename: %s" % os.path.basename(getattr(result, "source_dir", "") or ""),
    ]
    fixtures = getattr(result, "fixtures", {}) or {}
    if isinstance(fixtures, dict):
        for rel in sorted(fixtures):
            lines.append("fixture[%s]=%s" % (rel, fixtures[rel]))
    lines.append("")
    return "\n".join(lines)


def write_output(tool_dir, tool_name, result, out_path=None):
    path = out_path or os.path.join(tool_dir, "SELFTEST_OUTPUT.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(format_output(tool_name, result))
    return path


write_back = write_output
write_selftest_output = write_output


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a tool's self_test.py folder-alone in an isolated copy.")
    parser.add_argument("tool", help="tool name under tools/ or a path")
    parser.add_argument("--tools-dir", default=None)
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--root", dest="repo_root", default=None)
    parser.add_argument("--out", dest="out_path", default=None)
    parser.add_argument("--output", dest="out_path", default=None)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--keep-copy", action="store_true")
    parser.add_argument("--keep-temp", action="store_true")
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    tool_dir = find_tool_dir(args.tool, tools_dir=args.tools_dir, repo_root=args.repo_root)
    if tool_dir is None:
        print("tool not found: %s" % args.tool, file=sys.stderr)
        return 2
    tool_name = os.path.basename(tool_dir)
    result = run_tool(tool_dir, timeout=args.timeout, keep_copy=(args.keep_copy or args.keep_temp), write_output=not args.no_write)
    if args.out_path and result.output_path != args.out_path:
        try:
            write_output(tool_dir, tool_name, result, out_path=args.out_path)
            result.output_path = args.out_path
            result.evidence["output_path"] = args.out_path
        except OSError as exc:
            print("could not write SELFTEST_OUTPUT.md: %s" % exc, file=sys.stderr)
    sys.stdout.write(result[1] or "")
    sys.stderr.write(result[2] or "")
    return int(result[0])


if __name__ == "__main__":
    sys.exit(main())
