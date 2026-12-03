#!/usr/bin/env python3
"""Offline checker for relative Markdown links in a README.

Reads a Markdown file, finds inline links/images and
reference definitions, and checks every *relative*
target exists on disk relative to the Markdown file.
External targets (http/https/mailto/data: etc.),
protocol-relative targets, absolute paths starting
with '/', and anchor-only targets ('#section') are
ignored. Fragments ('#...') and queries ('?...') are
stripped before the existence check and percent-
escaping is decoded.

Stdlib only, no network, read-only. Exit: 0 clean,
1 broken links found or file unreadable, 2 usage error.

Usage: python3 readme_link_check.py PATH [--json]
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

INLINE_RE = re.compile(
    r"!?(?:\[[^\]]*\])\(\s*(<[^>\n]+>|[^\s()]+)"
    r"(?:\s+[\"'][^\"']*[\"'])?\s*\)")
REFDEF_RE = re.compile(
    r"^\s*\[[^\]]+\]\:\s*(<[^>\n]+>|\S+)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def _clean_target(raw):
    t = raw.strip()
    if t.startswith("<") and t.endswith(">"):
        t = t[1:-1].strip()
    if not t or t.startswith("#"):
        return None
    if t.startswith("//") or t.startswith("/"):
        return None
    if SCHEME_RE.match(t):
        return None
    t = t.split("#", 1)[0].split("?", 1)[0]
    if not t:
        return None
    return unquote(t)


def extract_links(text):
    """Return [{'line': n, 'target': raw, 'path': cleaned}...]."""
    if not isinstance(text, str):
        raise ValueError("markdown input must be text")
    found = []
    for lineno, raw_line in enumerate(text.splitlines(), 1):
        for m in INLINE_RE.finditer(raw_line):
            cleaned = _clean_target(m.group(1))
            if cleaned is not None:
                found.append({"line": lineno, "target": m.group(1),
                              "path": cleaned})
        m = REFDEF_RE.match(raw_line)
        if m:
            cleaned = _clean_target(m.group(1))
            if cleaned is not None:
                found.append({"line": lineno, "target": m.group(1),
                              "path": cleaned})
    return found


def check_text(text, base_dir):
    """Return {links_checked, broken:[...]} for markdown text."""
    links = extract_links(text)
    base = Path(base_dir)
    broken = []
    for link in links:
        if not (base / link["path"]).exists():
            broken.append(link)
    return {"links_checked": len(links), "broken": broken,
            "broken_count": len(broken)}


def check_file(path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"error": "%s: %s" % (type(exc).__name__, exc),
                "links_checked": 0, "broken": [], "broken_count": 0}
    result = check_text(text, p.resolve().parent)
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "error: %s" % result["error"]
    lines = ["links_checked: %d" % result["links_checked"],
             "broken: %d" % result["broken_count"]]
    for item in result["broken"]:
        lines.append("line %d: broken link: %s"
                     % (item["line"], item["path"]))
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    path, as_json = None, False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-") and path is None:
            path = a
        else:
            print("usage: python3 readme_link_check.py PATH [--json]")
            return 2
    if path is None:
        print("usage: python3 readme_link_check.py PATH [--json]")
        return 2
    result = check_file(path)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json
          else format_result(result))
    if result.get("error"):
        return 1
    return 1 if result["broken_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
