#!/usr/bin/env python3
"""Offline checker for Markdown heading hierarchy.

Checks ATX headings (# to ######) in a Markdown file:
  - no level skip greater than 1 (e.g. H1 then H3)
  - a single H1 (missing H1, or each extra H1, is an issue)
  - no empty headings (# with no text)

Headings inside fenced code blocks (backtick or
tilde fences) are ignored. Setext headings (underlined
with === or ---) are NOT recognised; see README.

Stdlib only, no network, read-only. Exit: 0 clean,
1 issues found or file unreadable, 2 usage error.

Usage: python3 heading_check.py PATH [--json]
"""
import json
import re
import sys
from pathlib import Path

FENCE = chr(96) * 3
TILDE_FENCE = "~" * 3
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+|[ \t]*$)(.*)$")
CLOSING_RE = re.compile(r"[ \t]+#+[ \t]*$")


def _fence_marker(line):
    s = line.lstrip()
    if s.startswith(FENCE):
        return (chr(96), len(s) - len(s.lstrip(chr(96))))
    if s.startswith(TILDE_FENCE):
        return ("~", len(s) - len(s.lstrip("~")))
    return None


def _clean_body(raw):
    stripped = raw.strip()
    if stripped and all(ch == "#" for ch in stripped):
        return ""
    return CLOSING_RE.sub("", raw).strip()


def extract_headings(text):
    """Return [{'line': n, 'level': int, 'text': str}...]."""
    if not isinstance(text, str):
        raise ValueError("markdown input must be text")
    headings = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for lineno, raw_line in enumerate(text.splitlines(), 1):
        marker = _fence_marker(raw_line)
        if marker is not None:
            char, length = marker
            if not in_fence:
                in_fence, fence_char, fence_len = True, char, length
            elif char == fence_char and length >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(raw_line)
        if not m:
            continue
        level = len(m.group(1))
        body = _clean_body(m.group(2))
        headings.append({"line": lineno, "level": level, "text": body})
    return headings


def check_text(text):
    """Return {headings_checked, issues:[...]} for markdown text."""
    headings = extract_headings(text)
    issues = []
    h1_lines = [h["line"] for h in headings if h["level"] == 1]
    if not h1_lines:
        issues.append({"line": 1 if headings else 1, "type": "missing_h1",
                       "detail": "no H1 heading found"})
    for ln in h1_lines[1:]:
        issues.append({"line": ln, "type": "multiple_h1",
                       "detail": "extra H1 heading (first at line %d)" % h1_lines[0]})
    prev = None
    for h in headings:
        if h["text"] == "":
            issues.append({"line": h["line"], "type": "empty_heading",
                           "detail": "H%d heading with no text" % h["level"]})
        if prev is not None and h["level"] > prev + 1:
            issues.append({"line": h["line"], "type": "level_skip",
                           "detail": "H%d after H%d skips a level" % (h["level"], prev)})
        prev = h["level"]
    issues.sort(key=lambda i: (i["line"], i["type"]))
    return {"headings_checked": len(headings), "issues": issues,
            "issue_count": len(issues)}


def check_file(path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"error": "%s: %s" % (type(exc).__name__, exc),
                "headings_checked": 0, "issues": [], "issue_count": 0}
    result = check_text(text)
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "error: %s" % result["error"]
    lines = ["headings_checked: %d" % result["headings_checked"],
             "issues: %d" % result["issue_count"]]
    for item in result["issues"]:
        lines.append("line %d: %s: %s" % (item["line"], item["type"], item["detail"]))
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
            print("usage: python3 heading_check.py PATH [--json]")
            return 2
    if path is None:
        print("usage: python3 heading_check.py PATH [--json]")
        return 2
    result = check_file(path)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    if result.get("error"):
        return 1
    return 1 if result["issue_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
