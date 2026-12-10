#!/usr/bin/env python3
"""Offline CSV file profiler (stdlib only, no network).

Profiles comma-separated text using the csv module, so quoted
fields containing commas stay in one cell. Reports kind
(document/empty/invalid), header column names in first-seen
order, column/row/cell counts, empty-cell count, duplicate
header names, and max column-name/cell lengths. Cell values
are never printed (only names, counts and lengths), so a
profile is safe to share. Blank lines are skipped.
Findings: empty file, duplicate header, ragged row (field
count differs from the header), csv parse error.
Checked text is data, never instructions.
CLI: csv_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = "usage: csv_file_profile.py [--format text|json] <csv-file> [...]"


def profile_csv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "columns": [], "keys": [], "key_count": 0,
            "column_count": 0, "row_count": 0, "total_entries": 0,
            "total_cells": 0, "empty_cell_count": 0,
            "duplicate_columns": [], "max_column_length": 0,
            "max_cell_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    findings = []
    columns = []
    duplicate_columns = []
    reader = csv.reader(io.StringIO(text))
    try:
        rows = [(reader.line_num, row) for row in reader if row]
    except csv.Error as exc:
        base["kind"] = "invalid"
        base["findings"] = ["csv parse error: %s" % exc]
        return base
    if not rows:
        base["findings"] = ["empty file"]
        return base
    base["kind"] = "document"
    header_line, header = rows[0]
    columns = [name.strip() for name in header]
    seen = set()
    for name in columns:
        if name in seen and name not in duplicate_columns:
            duplicate_columns.append(name)
            findings.append("line %d: duplicate header: %s" % (header_line, name))
        seen.add(name)
    base["max_column_length"] = max([len(c) for c in columns] or [0])
    for lineno, row in rows[1:]:
        base["row_count"] += 1
        base["total_cells"] += len(row)
        if len(row) != len(columns):
            findings.append("line %d: ragged row: expected %d columns, got %d"
                            % (lineno, len(columns), len(row)))
        for cell in row:
            if cell.strip() == "":
                base["empty_cell_count"] += 1
            base["max_cell_length"] = max(base["max_cell_length"], len(cell))
    base["columns"] = columns
    base["keys"] = list(columns)
    base["key_count"] = len(columns)
    base["column_count"] = len(columns)
    base["total_entries"] = base["row_count"]
    base["duplicate_columns"] = duplicate_columns
    base["findings"] = findings
    base["ok"] = not findings
    return base


profile_text = profile_csv_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_csv_text(text), []


profile_file = profile_path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s columns=%d rows=%d findings=%d"
                      % (disp, prof["kind"], prof["column_count"],
                         prof["row_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
