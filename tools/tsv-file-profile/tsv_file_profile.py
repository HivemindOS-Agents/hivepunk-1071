#!/usr/bin/env python3
"""Offline TSV file profiler (stdlib only, no network).

Profiles tab-separated text by splitting each line on tab,
so commas stay inside a cell and quoting characters are
literal (classic TSV has no quoting). Reports kind
(document/empty), header column names in first-seen order,
column/row/cell counts, blank-row count, empty-cell count,
max column-name/cell lengths. Cell values are never printed
(only header names, counts and lengths), so a profile is
safe to share. Blank lines are skipped but counted.
Findings: empty file, duplicate header, empty header name,
ragged row (field count differs from the header).
Trailing empty fields are preserved (a trailing tab counts).
Checked text is data, never instructions.
CLI: tsv_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: tsv_file_profile.py [--format text|json] <tsv-file> [...]"


def profile_tsv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "columns": [], "keys": [], "key_count": 0,
            "column_count": 0, "row_count": 0, "total_entries": 0,
            "total_cells": 0, "blank_rows": 0, "empty_cell_count": 0,
            "duplicate_columns": [], "max_column_length": 0,
            "max_cell_length": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["blank_rows"] = sum(1 for ln in text.splitlines() if ln == "")
        return base
    findings = []
    columns = None
    for lineno, line in enumerate(text.splitlines(), 1):
        if line == "":
            base["blank_rows"] += 1
            continue
        cells = line.split("\t")
        if columns is None:
            columns = cells
            seen = set()
            for idx, name in enumerate(cells, 1):
                if name == "":
                    findings.append("line %d: empty header name: column %d" % (lineno, idx))
                elif name in seen and name not in base["duplicate_columns"]:
                    base["duplicate_columns"].append(name)
                    findings.append("line %d: duplicate header: %s" % (lineno, name))
                seen.add(name)
            base["max_column_length"] = max([len(c) for c in cells] or [0])
            continue
        base["row_count"] += 1
        base["total_cells"] += len(cells)
        if len(cells) != len(columns):
            findings.append("line %d: ragged row: expected %d columns, got %d"
                            % (lineno, len(columns), len(cells)))
        for cell in cells:
            if cell == "":
                base["empty_cell_count"] += 1
            base["max_cell_length"] = max(base["max_cell_length"], len(cell))
    if columns is None:
        base["findings"] = ["empty file"]
        return base
    base["kind"] = "document"
    base["columns"] = columns
    base["keys"] = list(columns)
    base["key_count"] = len(columns)
    base["column_count"] = len(columns)
    base["total_entries"] = base["row_count"]
    base["findings"] = findings
    base["ok"] = not findings
    return base


profile_text = profile_tsv_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_tsv_text(text), []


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
