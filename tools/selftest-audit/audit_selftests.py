#!/usr/bin/env python3
"""Offline inventory of supplied tools/ folders.

For each tool folder reports present/missing GOAL.md,
README.md and self_test.py, and whether an ARTIFACTS/SELFTEST
record exists (ARTIFACTS.md, SELFTEST_OUTPUT.md, SELFTEST.md
or ARTIFACTS.txt). It only lists directories and checks
file existence: it never imports, executes, or otherwise
runs another tool, and it uses no network.

Usage:
  python3 audit_selftests.py [--json] TOOLS_ROOT [PATH...]
  python3 audit_selftests.py [--json] TOOL_FOLDER [TOOL_FOLDER...]

Exit codes: 0 every tool complete, 1 any tool missing a
required item, 2 usage error or unreadable supplied path.
Stdlib only.
"""
import argparse
import json
import sys
from pathlib import Path

REQUIRED = ("GOAL.md", "README.md", "self_test.py")
ARTIFACT_NAMES = ("ARTIFACTS.md", "SELFTEST_OUTPUT.md",
                  "SELFTEST.md", "ARTIFACTS.txt")


def _is_tool_like(path):
    for name in REQUIRED + ARTIFACT_NAMES:
        if (path / name).is_file():
            return True
    return any(path.glob("*.py"))


def expand_candidates(paths):
    """Expand supplied paths into tool-folder candidates.

    A path with subdirectories contributes each non-hidden
    subdirectory; a path that itself looks like a tool also
    contributes itself. Missing/non-directory paths contribute
    nothing (inventory reports them as errors).
    """
    candidates = []
    seen = set()
    for raw in paths:
        path = Path(raw)
        if not path.is_dir():
            continue
        found = []
        if _is_tool_like(path):
            found.append(path)
        try:
            subdirs = sorted(
                (d for d in path.iterdir()
                 if d.is_dir() and not d.name.startswith(".")),
                key=lambda d: d.name)
        except OSError:
            subdirs = []
        found.extend(subdirs)
        if not found:
            found.append(path)
        for cand in found:
            key = str(cand.resolve()) if cand.exists() else str(cand)
            if key not in seen:
                seen.add(key)
                candidates.append(cand)
    return candidates


def audit_tool(path):
    """Audit one tool folder; read-only existence checks."""
    path = Path(path)
    present = {name: (path / name).is_file() for name in REQUIRED}
    artifacts = [name for name in ARTIFACT_NAMES
                 if (path / name).is_file()]
    try:
        names = sorted(p.name for p in path.iterdir() if p.is_file())
    except OSError:
        names = []
    other_self_tests = [n for n in names
                        if n.startswith("self_test.")
                        and n != "self_test.py"]
    python_files = [n for n in names if n.endswith(".py")]
    missing = [name for name in REQUIRED if not present[name]]
    if not artifacts:
        missing.append("ARTIFACTS/SELFTEST record")
    return {
        "name": path.name,
        "path": str(path),
        "present": present,
        "artifacts_present": artifacts,
        "other_self_tests": other_self_tests,
        "python_files": python_files,
        "missing": missing,
        "complete": not missing,
    }


def inventory(paths):
    """Inventory supplied paths; return (report, errors)."""
    errors = []
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            errors.append("%s: not found" % raw)
        elif not path.is_dir():
            errors.append("%s: not a directory" % raw)
    candidates = expand_candidates(paths)
    tools = [audit_tool(c) for c in candidates]
    complete = sum(1 for t in tools if t["complete"])
    report = {
        "tools": tools,
        "errors": errors,
        "total": len(tools),
        "complete": complete,
        "incomplete": len(tools) - complete,
    }
    return report, errors


def format_report(report):
    lines = []
    for tool in report["tools"]:
        status = "complete" if tool["complete"] else "INCOMPLETE"
        lines.append("%s: %s" % (tool["name"], status))
        for name in REQUIRED:
            lines.append("  %s: %s" % (
                name, "present" if tool["present"][name] else "MISSING"))
        artifacts = tool["artifacts_present"]
        lines.append("  ARTIFACTS/SELFTEST record: %s" % (
            ", ".join(artifacts) if artifacts else "MISSING"))
        if tool["missing"]:
            lines.append("  missing: %s" % ", ".join(tool["missing"]))
        if tool["other_self_tests"]:
            lines.append("  other self-tests: %s" % ", ".join(
                tool["other_self_tests"]))
        if tool["python_files"]:
            lines.append("  python files: %s" % ", ".join(
                tool["python_files"]))
    for err in report["errors"]:
        lines.append("error: %s" % err)
    lines.append("total: %d complete: %d incomplete: %d" % (
        report["total"], report["complete"], report["incomplete"]))
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(
        description="Inventory tools/ folders: GOAL/README/self_test presence.")
    p.add_argument("paths", nargs="+",
                   help="tools root and/or individual tool folders")
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    report, errors = inventory(args.paths)
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if errors:
        return 2
    if report["total"] == 0:
        return 2
    return 0 if report["incomplete"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
