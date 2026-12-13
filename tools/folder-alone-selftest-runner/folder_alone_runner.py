#!/usr/bin/env python3
"""Run a tool folder's self_test.py alone, from inside its folder.

Stdlib-only, offline. The child runs with cwd set to the target
folder, PYTHONPATH removed and PYTHONNOUSERSITE=1, so it relies
only on files in its own folder plus the interpreter/stdlib.
The exact command, exit code and stdout/stderr are written to
SELFTEST_OUTPUT.md in that folder.

Usage:
  python3 folder_alone_runner.py tools/<name> [--timeout SECONDS]
                                              [--python EXE]
                                              [--output NAME]
  python3 folder_alone_runner.py <folder>|<name>|<...>/self_test.py

Exit: the child's exit code; 2 on usage/missing-test errors
(still logged when a folder exists); 124 on timeout.
"""
import os
import shlex
import subprocess
import sys

USAGE = ("usage: folder_alone_runner.py TARGET [--timeout SECONDS] "
         "[--python EXE] [--output NAME]")
DEFAULT_OUT = "SELFTEST_OUTPUT.md"
TIMEOUT_EXIT = 124
USAGE_EXIT = 2


def resolve_target(target):
    """Return (folder, self_test_path) for a folder/name/file target."""
    if not target:
        return None, None
    t = os.path.expanduser(str(target))
    if os.path.basename(t) == "self_test.py" and os.path.isfile(t):
        folder = os.path.dirname(os.path.abspath(t)) or "."
        return folder, os.path.abspath(t)
    if os.path.isdir(t):
        folder = os.path.abspath(t)
        return folder, os.path.join(folder, "self_test.py")
    # Bare name or tools/<name> relative to cwd / this script's repo root.
    candidates = []
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(here) if os.path.basename(here) != "tools" else here
    for base in (os.getcwd(), here, repo_root, os.path.dirname(repo_root)):
        candidates.append(os.path.join(base, "tools", t))
        candidates.append(os.path.join(base, t))
    for c in candidates:
        if os.path.isdir(c):
            folder = os.path.abspath(c)
            return folder, os.path.join(folder, "self_test.py")
    return None, None


def _fence(text):
    fence = "`" * 3
    while fence in text:
        fence += "`"
    return fence


def render_output(command, exit_code, stdout, stderr, note=None):
    cmd_line = shlex.join([str(c) for c in command])
    lines = ["# Self-test output", ""]
    if note:
        lines += [note, ""]
    lines += ["Command: `%s`" % cmd_line, "",
              "Exit code: %s" % exit_code, ""]
    for label, body in (("Stdout", stdout), ("Stderr", stderr)):
        body = body or ""
        f = _fence(body)
        lines += ["## %s" % label, "", f, body.rstrip("\n"), f, ""]
    return "\n".join(lines)


def run_folder_alone(target, python=None, timeout=None, out_name=None):
    """Run target's self_test.py alone; write SELFTEST_OUTPUT.md.

    Returns dict: folder, self_test, command, exit_code, stdout,
    stderr, output_path, timed_out. When the folder cannot be
    resolved, exit_code is 2 and output_path is None.
    """
    folder, script = resolve_target(target)
    out_name = out_name or DEFAULT_OUT
    py = python or sys.executable
    if folder is None:
        command = [py, os.path.join(str(target), "self_test.py")]
        return {"folder": None, "self_test": script, "command": command,
                "exit_code": USAGE_EXIT, "stdout": "",
                "stderr": "error: no such tool folder: %s" % target,
                "output_path": None, "timed_out": False}
    command = [py, script]
    output_path = os.path.join(folder, out_name)
    if not os.path.isfile(script):
        err = "error: no self_test.py in %s" % folder
        text = render_output(command, USAGE_EXIT, "", err + "\n",
                             note="No self_test.py was run.")
        _write(output_path, text)
        return {"folder": folder, "self_test": script, "command": command,
                "exit_code": USAGE_EXIT, "stdout": "", "stderr": err,
                "output_path": output_path, "timed_out": False}
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env["PYTHONNOUSERSITE"] = "1"
    env["PYTHONIOENCODING"] = env.get("PYTHONIOENCODING", "utf-8")
    stdout = stderr = ""
    exit_code = USAGE_EXIT
    timed_out = False
    note = None
    try:
        p = subprocess.run(command, cwd=folder, env=env, capture_output=True,
                           text=True, timeout=timeout)
        stdout, stderr, exit_code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        exit_code = TIMEOUT_EXIT
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        note = "Timed out after %s seconds." % timeout
    except OSError as exc:
        stderr = "error: could not run %s: %s" % (shlex.join(command), exc)
        note = "The self-test could not be started."
    text = render_output(command, exit_code, stdout, stderr, note=note)
    _write(output_path, text)
    return {"folder": folder, "self_test": script, "command": command,
            "exit_code": exit_code, "stdout": stdout, "stderr": stderr,
            "output_path": output_path, "timed_out": timed_out}


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _parse_args(argv):
    opts = {"target": None, "timeout": None, "python": None, "output": None}
    flags = {"--timeout": "timeout", "--python": "python", "--output": "output"}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            return "help"
        matched = None
        for key, name in flags.items():
            if a == key or a.startswith(key + "="):
                matched = name
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is not None:
            if value == "":
                return None
            opts[matched] = value
            continue
        if a.startswith("-") or opts["target"] is not None:
            return None
        opts["target"] = a
        i += 1
    if opts["target"] is None:
        return None
    if opts["timeout"] is not None:
        try:
            opts["timeout"] = float(opts["timeout"])
            if opts["timeout"] <= 0:
                return None
        except ValueError:
            return None
    if opts["output"] is not None and (
            os.path.basename(opts["output"]) != opts["output"]
            or opts["output"] in (".", "..")):
        return None
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts == "help":
        print(USAGE)
        return 0
    if opts is None:
        print(USAGE, file=sys.stderr)
        return USAGE_EXIT
    result = run_folder_alone(opts["target"], python=opts["python"],
                              timeout=opts["timeout"], out_name=opts["output"])
    if result["output_path"]:
        print("wrote %s (exit code %s)" % (result["output_path"],
                                          result["exit_code"]))
    else:
        print(result["stderr"], file=sys.stderr)
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
