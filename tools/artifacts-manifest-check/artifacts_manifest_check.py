#!/usr/bin/env python3
"""Offline checker for an ARTIFACTS.md-like manifest.

Checks a manifest file for:
  - entries whose tool folder lacks self_test.py,
    README.md or GOAL.md (missing_required_file,
    or missing_tool_folder when the folder itself
    does not exist),
  - UNRUN markers (unrun_marker), and
  - broken local paths (broken_local_path): local
    targets of Markdown links and slash-containing
    backtick paths that do not exist relative to
    the manifest file's directory.

An "entry" is any reference to tools/<name> in the
manifest (for example a bullet, a path, or a link
target). The tool folder is resolved as
<manifest-dir>/tools/<name>.

External targets (http://, https://, mailto:) and
fragment-only links (#...) are not checked and are
never fetched. No network, read-only.

Exit: 0 = clean, 1 = findings found or unreadable
input (missing file, directory, invalid UTF-8),
2 = usage error.

Usage: python3 artifacts_manifest_check.py PATH [--json]
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path

REQUIRED_FILES = ("self_test.py", "README.md", "GOAL.md")
TOOL_REF = re.compile(r"tools/([A-Za-z0-9._-]+)")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
BACKTICK = re.compile(r"`([^`\n]+)`")
EXTERNAL = ("http://", "https://", "mailto:")


def _local_target(raw):
    """Return the local part of a link target, or None."""
    target = raw.strip().strip("<>\"")
    if not target or target.startswith("#"):
        return None
    low = target.lower()
    if any(low.startswith(p) for p in EXTERNAL):
        return None
    target = target.split("#", 1)[0].split("?", 1)[0]
    if not target:
        return None
    return urllib.parse.unquote(target)


def _exists(base, target):
    if target.startswith("/"):
        return Path(target).exists()
    return (base / target).exists()


def check_text(text, base_dir, source="manifest"):
    """Check manifest text; base_dir resolves relative paths.

    Returns {'ok','file','findings','finding_count'};
    each finding is {'line','type','detail'}.
    Raises ValueError on bad input types.
    """
    if not isinstance(text, str):
        raise ValueError("manifest text must be a string")
    base = Path(base_dir)
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if "UNRUN" in line:
            findings.append({
                "line": lineno, "type": "unrun_marker",
                "detail": "line contains UNRUN marker: %s" % line.strip()[:120]})
        seen_tools = set()
        for name in TOOL_REF.findall(line):
            if name in seen_tools:
                continue
            seen_tools.add(name)
            folder = base / "tools" / name
            if not folder.is_dir():
                findings.append({
                    "line": lineno, "type": "missing_tool_folder",
                    "detail": "tools/%s: folder does not exist (resolved as %s)" % (name, folder)})
                continue
            for req in REQUIRED_FILES:
                if not (folder / req).is_file():
                    findings.append({
                        "line": lineno, "type": "missing_required_file",
                        "detail": "tools/%s lacks %s" % (name, req)})
        seen_paths = set()
        candidates = [m.group(1) for m in MD_LINK.finditer(line)]
        for m in BACKTICK.finditer(line):
            token = m.group(1).strip()
            if "/" in token and not any(token.lower().startswith(p) for p in EXTERNAL):
                candidates.append(token)
        for raw in candidates:
            target = _local_target(raw)
            if target is None or target in seen_paths:
                continue
            seen_paths.add(target)
            if not _exists(base, target):
                findings.append({
                    "line": lineno, "type": "broken_local_path",
                    "detail": "local path %r does not exist relative to %s" % (target, base)})
    return {"ok": not findings, "file": source,
            "findings": findings, "finding_count": len(findings)}


def check_file(path):
    """Read and check a manifest file; adds 'error'."""
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        detail = "%s: %s" % (type(exc).__name__, exc)
        return {"file": str(path), "error": detail, "ok": False,
                "findings": [{"line": None, "type": "unreadable", "detail": detail}],
                "finding_count": 1}
    result = check_text(text, p.parent, source=str(path))
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "%s: error: unreadable: %s" % (result["file"], result["error"])
    if result["ok"]:
        return "%s: ok: no findings" % result["file"]
    lines = []
    for f in result["findings"]:
        where = "%s:%s" % (result["file"], f["line"]) if f["line"] is not None else result["file"]
        lines.append("%s: %s: %s" % (where, f["type"], f["detail"]))
    lines.append("%s: %d finding(s)" % (result["file"], result["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 artifacts_manifest_check.py PATH [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if len(paths) != 1:
        print(USAGE)
        return 2
    result = check_file(paths[0])
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
