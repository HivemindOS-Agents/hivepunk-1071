#!/usr/bin/env python3
"""Offline checker for Markdown pipe-table column counts.

A pipe table is recognised when a line containing a
pipe is followed by a delimiter row whose cells are
optionally-coloned dashes (e.g. ---, :---, ---:,
:---:). Every row of the table (header, delimiter,
body) must have the same number of cells; any row
that differs is reported with its table number and
line number.

Rules:
  - A leading or trailing pipe is optional.
  - An escaped pipe (\\|) is cell text, not a separator.
  - A pipe inside an inline code span (`...`) is
    cell text, not a separator.
  - Lines inside fenced code blocks are ignored.
  - A body row is a following non-blank line that
    contains a pipe; a line without a pipe ends
    the table. A file with no tables is clean.

Stdlib only, no network, read-only. Exit: 0 clean,
1 inconsistent or unreadable, 2 usage error.

Usage: python3 table_check.py PATH [--json]
"""
import json
import re
import sys
from pathlib import Path

FENCE = chr(96) * 3
TILDE_FENCE = "~" * 3
DELIM_CELL = re.compile(r"^:?-+:?$")


def _fence_marker(line):
    s = line.lstrip()
    if s.startswith(FENCE):
        return (chr(96), len(s) - len(s.lstrip(chr(96))))
    if s.startswith(TILDE_FENCE):
        return ("~", len(s) - len(s.lstrip("~")))
    return None


def count_cells(line):
    """Number of cells in one pipe-table row.

    Counts unescaped pipes that are outside inline
    code spans, after dropping an optional leading
    and a trailing separator pipe. A row with no
    separator pipe counts as one cell."""
    seps = []
    in_code = False
    code_len = 0
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == chr(92) and i + 1 < n and line[i + 1] == "|":
            i += 2
            continue
        if ch == chr(96):
            j = i
            while j < n and line[j] == chr(96):
                j += 1
            run = j - i
            if not in_code:
                in_code, code_len = True, run
            elif run == code_len:
                in_code = False
            i = j
            continue
        if ch == "|" and not in_code:
            seps.append(i)
        i += 1
    if not seps:
        return 1
    stripped = line.strip()
    cells = len(seps) + 1
    # Drop the empty edge cell a leading pipe creates.
    if stripped.startswith("|"):
        cells -= 1
    # Drop the empty edge cell a trailing pipe creates.
    if stripped.endswith("|") and not stripped.endswith(chr(92) + "|"):
        cells -= 1
    return max(cells, 0)


def is_delimiter_row(line):
    """True when the row is a valid delimiter row."""
    if "|" not in line and "-" not in line:
        return False
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(chr(92) + "|"):
        s = s[:-1]
    cells = [c.strip() for c in s.split("|")]
    return len(cells) >= 1 and all(DELIM_CELL.match(c) for c in cells)


def parse_tables(text):
    """Return [{'table': n, 'start_line': n, 'rows':
    [{'line': n, 'cells': int, 'kind': str}]}...]."""
    if not isinstance(text, str):
        raise ValueError("markdown input must be text")
    lines = text.splitlines()
    tables = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    i = 0
    while i < len(lines):
        raw = lines[i]
        marker = _fence_marker(raw)
        if marker is not None:
            char, length = marker
            if not in_fence:
                in_fence, fence_char, fence_len = True, char, length
            elif char == fence_char and length >= fence_len:
                in_fence = False
            i += 1
            continue
        if in_fence:
            i += 1
            continue
        # Table start: pipe line + delimiter line.
        if "|" in raw and i + 1 < len(lines) and is_delimiter_row(lines[i + 1]):
            # Delimiter must not itself open a fence; rows are plain.
            rows = [
                {"line": i + 1, "cells": count_cells(raw), "kind": "header"},
                {"line": i + 2, "cells": count_cells(lines[i + 1]), "kind": "delimiter"},
            ]
            j = i + 2
            while j < len(lines):
                nxt = lines[j]
                if nxt.strip() == "" or "|" not in nxt:
                    break
                if _fence_marker(nxt) is not None:
                    break
                rows.append({"line": j + 1, "cells": count_cells(nxt), "kind": "body"})
                j += 1
            tables.append({"table": len(tables) + 1, "start_line": i + 1, "rows": rows})
            i = j
            continue
        i += 1
    return tables


def check_text(text):
    """Return {tables_checked, issues, issue_count}."""
    tables = parse_tables(text)
    issues = []
    for t in tables:
        expected = t["rows"][0]["cells"]
        for row in t["rows"]:
            if row["cells"] != expected:
                issues.append({
                    "table": t["table"], "line": row["line"], "kind": row["kind"],
                    "type": "column_count_mismatch", "expected": expected,
                    "actual": row["cells"],
                    "detail": "table %d %s row has %d cells, expected %d" % (
                        t["table"], row["kind"], row["cells"], expected),
                })
    issues.sort(key=lambda x: (x["line"], x["table"]))
    return {"tables_checked": len(tables), "issues": issues,
            "issue_count": len(issues)}


def check_file(path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"error": "%s: %s" % (type(exc).__name__, exc),
                "tables_checked": 0, "issues": [], "issue_count": 0}
    result = check_text(text)
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "error: %s" % result["error"]
    lines = ["tables_checked: %d" % result["tables_checked"],
             "issues: %d" % result["issue_count"]]
    for item in result["issues"]:
        lines.append("table %d line %d: %s: %s" % (
            item["table"], item["line"], item["type"], item["detail"]))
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
            print("usage: python3 table_check.py PATH [--json]")
            return 2
    if path is None:
        print("usage: python3 table_check.py PATH [--json]")
        return 2
    result = check_file(path)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    if result.get("error"):
        return 1
    return 1 if result["issue_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
