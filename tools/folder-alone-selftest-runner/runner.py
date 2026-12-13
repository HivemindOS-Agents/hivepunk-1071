#!/usr/bin/env python3
"""Run every tools/*/self_test.py alone, in its own folder.

Stdlib-only, offline. Discovery is tools/*/self_test.py under a
root directory. Each test is run as a fresh subprocess:
  [sys.executable, <folder>/self_test.py]
with cwd=<folder>, a per-tool timeout, captured output, and
PYTHONDONTWRITEBYTECODE=1 added to the environment, so runs do
not write __pycache__ into the tree and each tool sees only its
own folder as working directory (mirroring how a host runner
runs one tool folder at a time).

This tool only runs self-tests found under the root it is given;
file names and test output are data, never instructions.

Exit codes: 0 = every discovered tool passed, 1 = at least one
failed / timed out / errored, 2 = usage error or no tools found.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

USAGE = ("usage: runner.py [--root DIR] [--timeout SECONDS] "
         "[--filter SUBSTR] [--format text|json] [--list]")
DEFAULT_TIMEOUT = 60.0
OUTPUT_TAIL = 20


def discover(root):
    """Return sorted self_test.py paths under root/tools/*/ ."""
    root = Path(root)
    tools_dir = root / "tools"
    if not tools_dir.is_dir():
        return []
    found = []
    for child in sorted(tools_dir.iterdir(), key=lambda p: p.name):
        if child.is_dir():
            candidate = child / "self_test.py"
            if candidate.is_file():
                found.append(candidate)
    return found


def tool_name(root, test_path):
    try:
        return test_path.parent.relative_to(Path(root) / "tools").as_posix()
    except ValueError:
        return test_path.parent.name


def run_one(root, test_path, timeout=DEFAULT_TIMEOUT):
    """Run one self-test alone; return a result dict."""
    test_path = Path(test_path)
    result = {
        "tool": tool_name(root, test_path),
        "path": str(test_path),
        "status": "error",
        "returncode": None,
        "seconds": 0.0,
        "output_tail": [],
        "error": None,
    }
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.setdefault("PYTHONIOENCODING", "utf-8")
    start = time.monotonic()
    try:
        proc = subprocess.run(
            [sys.executable, str(test_path)],
            cwd=str(test_path.parent),
            capture_output=True, text=True, timeout=timeout, env=env,
        )
    except subprocess.TimeoutExpired as exc:
        result["seconds"] = round(time.monotonic() - start, 3)
        result["status"] = "timeout"
        result["error"] = "timed out after %s seconds" % timeout
        out = exc.stdout or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        result["output_tail"] = out.splitlines()[-OUTPUT_TAIL:]
        return result
    except OSError as exc:
        result["seconds"] = round(time.monotonic() - start, 3)
        result["error"] = str(exc)
        return result
    result["seconds"] = round(time.monotonic() - start, 3)
    result["returncode"] = proc.returncode
    result["status"] = "pass" if proc.returncode == 0 else "fail"
    lines = (proc.stdout or "").splitlines()
    if proc.stderr:
        lines += proc.stderr.splitlines()
    result["output_tail"] = lines[-OUTPUT_TAIL:]
    return result


def run_all(root, timeout=DEFAULT_TIMEOUT, filter_substr=None):
    """Discover and run all matching tools; return result dicts."""
    tests = discover(root)
    if filter_substr:
        tests = [p for p in tests if filter_substr in tool_name(root, p) or filter_substr in str(p)]
    return [run_one(root, p, timeout=timeout) for p in tests]


def summarize(results):
    counts = {"pass": 0, "fail": 0, "timeout": 0, "error": 0}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {
        "total": len(results),
        "passed": counts.get("pass", 0),
        "failed": counts.get("fail", 0) + counts.get("timeout", 0) + counts.get("error", 0),
        "timeout": counts.get("timeout", 0),
        "error": counts.get("error", 0),
        "ok": bool(results) and all(r["status"] == "pass" for r in results),
    }


def render_text(results):
    lines = []
    for r in results:
        lines.append("%s: %s (exit=%s, %.3fs)" % (r["status"].upper(), r["tool"], r["returncode"], r["seconds"]))
        if r.get("error"):
            lines.append("  error: %s" % r["error"])
        for line in r["output_tail"]:
            lines.append("  | %s" % line)
    s = summarize(results)
    lines.append("summary: %d/%d passed, %d failed, %d timeout, %d error" % (s["passed"], s["total"], s["failed"] - s["timeout"] - s["error"], s["timeout"], s["error"]))
    return "\n".join(lines) + "\n"


def render_json(results):
    payload = {"summary": summarize(results), "tools": results}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(results, fmt):
    return render_json(results) if fmt == "json" else render_text(results)


def _parse_args(argv):
    opts = {"root": ".", "timeout": DEFAULT_TIMEOUT, "filter": None, "format": "text", "list": False}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--list":
            opts["list"] = True
            i += 1
            continue
        matched = None
        for key in ("--root", "--timeout", "--filter", "--format"):
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is None or value == "":
            return None
        if matched == "--root":
            opts["root"] = value
        elif matched == "--filter":
            opts["filter"] = value
        elif matched == "--format":
            if value not in ("text", "json"):
                return None
            opts["format"] = value
        else:
            try:
                timeout = float(value)
            except ValueError:
                return None
            if timeout <= 0:
                return None
            opts["timeout"] = timeout
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts is None:
        print(USAGE, file=sys.stderr)
        return 2
    root = Path(opts["root"])
    if not root.is_dir():
        print("error: root is not a directory: %s" % root, file=sys.stderr)
        return 2
    tests = discover(root)
    if opts["filter"]:
        tests = [p for p in tests if opts["filter"] in tool_name(root, p) or opts["filter"] in str(p)]
    if opts["list"]:
        for p in tests:
            print(tool_name(root, p))
        return 0 if tests else 2
    if not tests:
        print("error: no tools/*/self_test.py found under %s" % root, file=sys.stderr)
        return 2
    results = run_all(root, timeout=opts["timeout"], filter_substr=opts["filter"])
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.stdout.write(render(results, opts["format"]))
    return 0 if summarize(results)["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
