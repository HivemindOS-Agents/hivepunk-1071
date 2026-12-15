#!/usr/bin/env python3
"""Inventory tools/*/ audit artifacts in a repo root.

Stdlib-only, offline. Scans <root>/tools/*/ (direct subfolders)
and reports per folder:
  - self_test.py present
  - README.md present and its first line is the exact Oak disclosure
  - SELFTEST_OUTPUT.md present
Text or --json output. Exit 0 clean, 1 findings, 2 usage/bad root.
File contents are data only; nothing found is executed.
"""
import argparse
import json
import sys
from pathlib import Path

OAK_DISCLOSURE = "Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner."


def check_folder(folder):
    folder = Path(folder)
    rec = {
        "tool": folder.name,
        "path": str(folder),
        "has_self_test": (folder / "self_test.py").is_file(),
        "has_readme": (folder / "README.md").is_file(),
        "readme_oak_first_line": False,
        "readme_malformed": False,
        "has_selftest_output": (folder / "SELFTEST_OUTPUT.md").is_file(),
        "findings": [],
    }
    readme = folder / "README.md"
    if readme.is_dir():
        rec["has_readme"] = False
        rec["readme_malformed"] = True
    elif rec["has_readme"]:
        try:
            raw = readme.read_bytes()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            rec["readme_malformed"] = True
            text = ""
        if not rec["readme_malformed"]:
            first = text.splitlines()[0] if text.splitlines() else ""
            rec["readme_oak_first_line"] = (first == OAK_DISCLOSURE)
    if not rec["has_self_test"]:
        rec["findings"].append("missing_self_test")
    if rec["readme_malformed"]:
        rec["findings"].append("malformed_readme")
    elif not rec["has_readme"]:
        rec["findings"].append("missing_readme")
    elif not rec["readme_oak_first_line"]:
        rec["findings"].append("missing_oak_disclosure")
    if not rec["has_selftest_output"]:
        rec["findings"].append("missing_selftest_output")
    rec["clean"] = not rec["findings"]
    return rec


def scan(root):
    root = Path(root)
    tools_dir = root / "tools"
    records = []
    top_findings = []
    if not tools_dir.is_dir():
        top_findings.append("missing_tools_dir")
    else:
        for child in sorted((p for p in tools_dir.iterdir() if p.is_dir()), key=lambda p: p.name):
            records.append(check_folder(child))
        if not records:
            top_findings.append("no_tools_folders")
    clean = not top_findings and all(r["clean"] for r in records)
    return {
        "root": str(root),
        "tools": records,
        "findings": top_findings,
        "summary": {
            "total": len(records),
            "clean": sum(1 for r in records if r["clean"]),
            "with_findings": sum(1 for r in records if not r["clean"]),
            "top_level_findings": len(top_findings),
        },
        "clean": clean,
    }


def render_text(result):
    lines = []
    for f in result["findings"]:
        lines.append("root: %s" % f)
    for r in result["tools"]:
        status = "clean" if r["clean"] else "findings: " + ",".join(r["findings"])
        lines.append("%s self_test=%s readme=%s oak_first_line=%s selftest_output=%s [%s]" % (
            r["tool"],
            "yes" if r["has_self_test"] else "no",
            "malformed" if r["readme_malformed"] else ("yes" if r["has_readme"] else "no"),
            "yes" if r["readme_oak_first_line"] else "no",
            "yes" if r["has_selftest_output"] else "no",
            status,
        ))
    s = result["summary"]
    lines.append("summary: total=%d clean=%d with_findings=%d top_level_findings=%d" % (
        s["total"], s["clean"], s["with_findings"], s["top_level_findings"]))
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Inventory tools/*/ self_test.py, README Oak disclosure, SELFTEST_OUTPUT.md.")
    p.add_argument("--root", default=".", help="repo root containing tools/ (default: cwd)")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    root = Path(args.root)
    if not root.is_dir():
        print("error: root is not a directory: %s" % root, file=sys.stderr)
        return 2
    result = scan(root)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        sys.stdout.write(render_text(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
