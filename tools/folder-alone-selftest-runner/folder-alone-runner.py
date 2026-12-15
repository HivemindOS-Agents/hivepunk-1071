#!/usr/bin/env python3
"""Run a tool folder's self_test.py alone, as the host runner does.

Stdlib only. Runs [sys.executable, self_test.py] with cwd=folder
(as a path string), capturing combined stdout/stderr, with a timeout.
Reports PASS (exit 0), FAIL (non-zero / missing test), or TIMEOUT,
with exit code and the last --tail lines of output.

Exit codes: 0 every folder PASS; 1 any FAIL/TIMEOUT/missing;
2 usage error (bad args, bad timeout/tail, no folders).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_TIMEOUT = 120.0
DEFAULT_TAIL = 20


def tail_lines(text, n):
    if not text or n <= 0:
        return ""
    lines = text.splitlines()
    return "\n".join(lines[-n:])


def run_folder(folder, timeout=DEFAULT_TIMEOUT, tail=DEFAULT_TAIL):
    """Run one folder; return dict with folder/status/exit_code/output/timed_out."""
    folder = Path(folder)
    result = {"folder": str(folder), "status": "FAIL", "exit_code": None,
              "timed_out": False, "output": ""}
    test = folder / "self_test.py"
    if not folder.is_dir():
        result["output"] = "not a directory: %s" % folder
        return result
    if not test.is_file():
        result["output"] = "no self_test.py in %s" % folder
        return result
    try:
        p = subprocess.run([sys.executable, str(test)], cwd=str(folder),
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or ""
        if isinstance(out, bytes):
            out = out.decode(errors="replace")
        err = exc.stderr or ""
        if isinstance(err, bytes):
            err = err.decode(errors="replace")
        result.update(status="TIMEOUT", exit_code=None, timed_out=True,
                      output=tail_lines(out + err, tail))
        return result
    except OSError as exc:
        result["output"] = "could not run: %s" % exc
        return result
    result["exit_code"] = p.returncode
    result["status"] = "PASS" if p.returncode == 0 else "FAIL"
    result["output"] = tail_lines((p.stdout or "") + (p.stderr or ""), tail)
    return result


def discover_tools(tools_dir):
    """Sorted direct subdirs of tools_dir containing a self_test.py."""
    base = Path(tools_dir)
    if not base.is_dir():
        return []
    return sorted(d for d in base.iterdir()
                  if d.is_dir() and (d / "self_test.py").is_file())


def default_tools_dir():
    # cwd/tools first, then <this file's repo>/tools, then tools/ anyway.
    candidates = [Path.cwd() / "tools",
                  Path(__file__).resolve().parent.parent / "tools",
                  Path(__file__).resolve().parent / "tools"]
    for c in candidates:
        if c.is_dir():
            return c
    return Path("tools")


def format_result(r):
    code = "-" if r["exit_code"] is None else str(r["exit_code"])
    head = "%s %s (exit %s)" % (r["status"], r["folder"], code)
    if r["output"]:
        return head + "\n" + r["output"]
    return head


def main(argv=None):
    p = argparse.ArgumentParser(description="Run tool folders' self_test.py alone (cwd=folder, timeout, tail output).")
    p.add_argument("folders", nargs="*", help="tool folder(s) containing self_test.py")
    p.add_argument("--all", action="store_true", help="run every tools/*/self_test.py under --tools-dir")
    p.add_argument("--tools-dir", default=None, help="root for --all (default: found tools/ directory)")
    p.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="per-folder timeout seconds (default 120)")
    p.add_argument("--tail", type=int, default=DEFAULT_TAIL, help="output tail lines to show (default 20)")
    p.add_argument("--json", action="store_true", help="emit JSON results instead of text lines")
    args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    if args.timeout <= 0 or args.tail < 0:
        print("error: --timeout must be > 0 and --tail >= 0", file=sys.stderr)
        return 2
    folders = list(args.folders)
    if args.all:
        tools_dir = Path(args.tools_dir) if args.tools_dir else default_tools_dir()
        found = discover_tools(tools_dir)
        folders.extend(str(d) for d in found)
        if not found and not folders:
            print("error: no tool folders with self_test.py under %s" % tools_dir, file=sys.stderr)
            return 2
    if not folders:
        print("error: give at least one folder, or --all", file=sys.stderr)
        return 2
    results = [run_folder(f, timeout=args.timeout, tail=args.tail) for f in folders]
    if args.json:
        print(json.dumps({"results": results,
                          "passed": sum(r["status"] == "PASS" for r in results),
                          "failed": sum(r["status"] != "PASS" for r in results)}, indent=2))
    else:
        for r in results:
            print(format_result(r))
        print("passed=%d failed=%d total=%d" % (
            sum(r["status"] == "PASS" for r in results),
            sum(r["status"] != "PASS" for r in results), len(results)))
    return 0 if all(r["status"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
