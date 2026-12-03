#!/usr/bin/env python3
"""Offline checker for excessive line length.

Checks a text or Markdown file for lines whose
character count exceeds a configurable maximum
(default 100). Each over-limit line is reported
as file:line:length.

Rules:
  - Length is the number of characters in the
    line, excluding the line ending (LF or CRLF).
    A tab counts as one character.
  - A line exactly at the limit is clean; only
    longer lines are reported.
  - An empty file is clean.
  - The file is only read, never edited.

Stdlib only, no network, read-only. Exit: 0 clean,
1 findings or unreadable file, 2 usage error.

Usage: python3 line_length_check.py PATH [PATH ...]
       [--max N] [--json]
"""
import json
import sys
from pathlib import Path

DEFAULT_MAX = 100


def _validate_max(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("max length must be an integer")
    if value < 1:
        raise ValueError("max length must be at least 1")
    return value


def check_text(text, max_length=DEFAULT_MAX):
    """Return {'lines_checked','issues','issue_count'}.

    Each issue is {'line','length','type','detail'}.
    Raises ValueError on non-text input or bad max.
    """
    if not isinstance(text, str):
        raise ValueError("text input must be a string")
    max_length = _validate_max(max_length)
    issues = []
    lines = text.splitlines()
    for number, line in enumerate(lines, start=1):
        length = len(line)
        if length > max_length:
            issues.append({
                "line": number,
                "length": length,
                "type": "line_too_long",
                "detail": "line %d is %d characters, exceeding max %d" % (
                    number, length, max_length),
            })
    return {"max_length": max_length,
            "lines_checked": len(lines), "issues": issues,
            "issue_count": len(issues)}


def check_file(path, max_length=DEFAULT_MAX):
    """Check one file; adds 'file' and 'error'."""
    max_length = _validate_max(max_length)
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": str(path),
                "error": "%s: %s" % (type(exc).__name__, exc),
                "max_length": max_length, "lines_checked": 0,
                "issues": [], "issue_count": 0}
    result = check_text(text, max_length)
    result["file"] = str(path)
    result["error"] = None
    return result


def check_files(paths, max_length=DEFAULT_MAX):
    """Aggregate checks over one or more paths."""
    max_length = _validate_max(max_length)
    results = [check_file(p, max_length) for p in paths]
    issue_count = sum(r["issue_count"] for r in results)
    has_error = any(r.get("error") for r in results)
    return {"max_length": max_length,
            "files_checked": len(results), "files": results,
            "issue_count": issue_count, "has_error": has_error}


def format_result(result):
    """One 'file:line:length: type: detail' line per finding."""
    if "files" in result:
        lines = []
        for r in result["files"]:
            lines.extend(format_result(r).splitlines())
        return "\n".join(lines) if lines else "clean"
    if result.get("error"):
        return "%s: error: %s" % (result["file"], result["error"])
    if not result["issues"]:
        return "%s: clean" % result["file"]
    return "\n".join(
        "%s:%d:%d: %s: %s" % (result["file"], i["line"], i["length"], i["type"], i["detail"])
        for i in result["issues"])


USAGE = "usage: python3 line_length_check.py PATH [PATH ...] [--max N] [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    max_length = DEFAULT_MAX
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            as_json = True
        elif a == "--max":
            i += 1
            if i >= len(args):
                print(USAGE)
                return 2
            try:
                max_length = _validate_max(int(args[i]))
            except ValueError:
                print(USAGE)
                return 2
        elif a.startswith("--max="):
            try:
                max_length = _validate_max(int(a[len("--max="):]))
            except ValueError:
                print(USAGE)
                return 2
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print(USAGE)
            return 2
        i += 1
    if not paths:
        print(USAGE)
        return 2
    result = check_files(paths, max_length)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 1 if (result["has_error"] or result["issue_count"]) else 0


if __name__ == "__main__":
    sys.exit(main())
