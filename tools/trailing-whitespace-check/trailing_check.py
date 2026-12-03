#!/usr/bin/env python3
"""Offline checker for trailing whitespace and final newline.

Checks a text or Markdown file for:
  - trailing_whitespace: a line ending in a space or tab
    (reported as file:line with the column of the
    first trailing whitespace character)
  - missing_final_newline: a non-empty file whose last
    character is not a newline (reported at the last
    line)

Rules:
  - A file that is empty is clean.
  - CRLF line endings: the CR is part of the line
    ending, not trailing whitespace; spaces/tabs
    before the CR are reported.
  - Only space and tab count as trailing whitespace;
    other characters (including form feed) do not.
  - The file is only read, never edited.

Stdlib only, no network, read-only. Exit: 0 clean,
1 findings or unreadable file, 2 usage error.

Usage: python3 trailing_check.py PATH [PATH ...] [--json]
"""
import json
import sys
from pathlib import Path

TRAILING = " \t"


def check_text(text):
    """Return {'lines_checked': int, 'issues': [...], 'issue_count': int}.

    Each issue is {'line': int, 'column': int, 'type': str,
    'detail': str}. Raises ValueError on non-text input.
    """
    if not isinstance(text, str):
        raise ValueError("text input must be a string")
    issues = []
    lines = text.splitlines()
    for number, line in enumerate(lines, start=1):
        # Strip a trailing CR left by splitlines on CRLF files
        # is unnecessary: splitlines already removes it.
        body = line.rstrip(TRAILING)
        if len(body) != len(line):
            issues.append({
                "line": number,
                "column": len(body) + 1,
                "type": "trailing_whitespace",
                "detail": "trailing whitespace at line %d column %d"
                         % (number, len(body) + 1),
            })
    if text != "" and not text.endswith("\n"):
        last = len(lines) if lines else 1
        last_text = lines[-1] if lines else ""
        issues.append({
            "line": last,
            "column": len(last_text) + 1,
            "type": "missing_final_newline",
            "detail": "missing final newline at line %d" % last,
        })
    issues.sort(key=lambda x: (x["line"], x["type"]))
    return {"lines_checked": len(lines), "issues": issues,
            "issue_count": len(issues)}


def check_file(path):
    """Check one file; adds 'file' and 'error' to the result."""
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": str(path), "error": "%s: %s" % (type(exc).__name__, exc),
                "lines_checked": 0, "issues": [], "issue_count": 0}
    result = check_text(text)
    result["file"] = str(path)
    result["error"] = None
    return result


def check_files(paths):
    """Aggregate check_files over one or more paths."""
    results = [check_file(p) for p in paths]
    issue_count = sum(r["issue_count"] for r in results)
    has_error = any(r.get("error") for r in results)
    return {"files_checked": len(results), "files": results,
            "issue_count": issue_count, "has_error": has_error}


def format_result(result):
    """One 'file:line: type: detail' line per finding."""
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
        "%s:%d: %s: %s" % (result["file"], i["line"], i["type"], i["detail"])
        for i in result["issues"])


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print("usage: python3 trailing_check.py PATH [PATH ...] [--json]")
            return 2
    if not paths:
        print("usage: python3 trailing_check.py PATH [PATH ...] [--json]")
        return 2
    result = check_files(paths)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 1 if (result["has_error"] or result["issue_count"]) else 0


if __name__ == "__main__":
    sys.exit(main())
