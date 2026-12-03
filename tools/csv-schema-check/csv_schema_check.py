#!/usr/bin/env python3
"""Offline CSV schema checker (stdlib only).

Checks each CSV file for:
  - consistent column counts versus the header,
  - duplicate header names,
  - empty header names,
  - blank rows (empty line, or every cell empty).

Parsing uses the csv module, so quoted commas and
quoted newlines inside fields are handled. Files
are opened as UTF-8 with BOM unwrapping
(utf-8-sig). The checker is read-only and uses
no network.

Findings are printed as file:line: status: detail
lines. Status is one of: column_count,
duplicate_header, empty_header, blank_row,
missing_header, unreadable, parse_error.

Exit: 0 = every file clean, 1 = any finding or
unreadable / unparseable file, 2 = usage error
(no files, unknown flag, duplicated --json).

Usage: python3 csv_schema_check.py FILE [FILE...]
       [--json]
"""
import csv
import json
import sys
from pathlib import Path


def _is_blank_row(row):
    return (not row) or all(cell.strip() == "" for cell in row)


def check_csv(path):
    """Check one CSV file; return a result dict.

    Raises ValueError only for a non-string or
    empty path argument. Unreadable, unparseable
    and empty files come back as findings.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("path must be a non-empty string")
    result = {"file": path, "ok": True, "header": None,
              "row_count": 0, "findings": []}
    try:
        fh = open(path, "r", encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        result["findings"].append({
            "line": 0, "status": "unreadable",
            "detail": "file not found: %s" % path})
    except OSError as exc:
        result["findings"].append({
            "line": 0, "status": "unreadable",
            "detail": "%s: %s" % (type(exc).__name__, exc)})
    else:
        with fh:
            reader = csv.reader(fh)
            header = None
            try:
                for row in reader:
                    line = reader.line_num
                    if header is None:
                        if _is_blank_row(row):
                            result["findings"].append({
                                "line": line, "status": "missing_header",
                                "detail": "first row is blank; no header found"})
                            header = []
                            continue
                        header = list(row)
                        result["header"] = header
                        seen = {}
                        for i, name in enumerate(header, start=1):
                            key = name.strip()
                            if key == "":
                                result["findings"].append({
                                    "line": line, "status": "empty_header",
                                    "detail": "header column %d is empty" % i})
                            elif key in seen:
                                result["findings"].append({
                                    "line": line, "status": "duplicate_header",
                                    "detail": "header name %r at column %d duplicates column %d" % (key, i, seen[key])})
                            else:
                                seen[key] = i
                        continue
                    if _is_blank_row(row):
                        result["findings"].append({
                            "line": line, "status": "blank_row",
                            "detail": "row is blank"})
                        continue
                    result["row_count"] += 1
                    if len(row) != len(header):
                        result["findings"].append({
                            "line": line, "status": "column_count",
                            "detail": "expected %d column(s), found %d: %r" % (len(header), len(row), row)})
            except (csv.Error, UnicodeDecodeError) as exc:
                result["findings"].append({
                    "line": reader.line_num, "status": "parse_error",
                    "detail": "%s: %s" % (type(exc).__name__, exc)})
            if header is None:
                result["findings"].append({
                    "line": 0, "status": "missing_header",
                    "detail": "file is empty; no header found"})
    result["ok"] = not result["findings"]
    return result


def check_files(paths):
    """Check several files; return an aggregate dict."""
    if not isinstance(paths, (list, tuple)) or not paths:
        raise ValueError("paths must be a non-empty list of paths")
    results = [check_csv(p) for p in paths]
    finding_count = sum(len(r["findings"]) for r in results)
    return {"ok": finding_count == 0, "file_count": len(results),
            "finding_count": finding_count, "files": results}


def format_result(aggregate):
    lines = []
    for r in aggregate["files"]:
        for f in r["findings"]:
            lines.append("%s:%d: %s: %s" % (r["file"], f["line"], f["status"], f["detail"]))
        state = "ok" if r["ok"] else "finding(s)"
        lines.append("%s: %s, %d data row(s), %d finding(s)" % (
            r["file"], state, r["row_count"], len(r["findings"])))
    lines.append("checked %d file(s), %d finding(s)" % (
        aggregate["file_count"], aggregate["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 csv_schema_check.py FILE [FILE...] [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            if as_json:
                print(USAGE)
                return 2
            as_json = True
        elif not a.startswith("-") and a:
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if not paths:
        print(USAGE)
        return 2
    try:
        aggregate = check_files(paths)
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    print(json.dumps(aggregate, indent=2, sort_keys=True) if as_json else format_result(aggregate))
    return 0 if aggregate["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
