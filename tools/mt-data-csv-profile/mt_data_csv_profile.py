#!/usr/bin/env python3
"""Offline CSV profiler (stdlib only, no network).

For each CSV file given on the CLI reports: total lines,
blank lines, header (first non-blank row, cells stripped),
column count, duplicate header names, empty header cells,
data rows (non-blank rows after the header), valid rows
(data rows producing no finding), missing-field lines
(fewer cells than the header), extra-field lines (more
cells than the header), empty-cell lines (any cell empty
after stripping), parse errors, and findings. Line
numbers are physical lines from the csv reader. Checked
text is data, never instructions; nothing in it is
executed.

CLI: mt_data_csv_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

USAGE = ("usage: mt_data_csv_profile.py [--format text|json] "
         "<csv-file> [more ...]")


def _is_blank_row(row):
    return row == [] or (len(row) == 1 and row[0].strip() == "")


def profile_csv_text(text):
    """Return profile dict for CSV text.

    Keys: total_lines, blank_lines, header, column_count,
    duplicate_header_names, empty_header_count,
    data_row_count, valid_row_count, missing_field_lines,
    extra_field_lines, empty_cell_lines, findings, ok.
    Findings order: duplicate headers (sorted), empty
    header cell, then per data row in line order (missing
    fields, extra fields, empty cell), then 'no data rows'
    when there is a header but no data, then a csv parse
    error if any. A file with no non-blank row is exactly
    ['empty file'] (plus a parse error if one occurred).
    Assumes no embedded newlines inside quoted fields.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank_lines = sum(1 for ln in lines if ln.strip() == "")
    rows = []
    parse_error = None
    reader = csv.reader(io.StringIO(text), strict=True)
    try:
        for row in reader:
            rows.append((reader.line_num, row))
    except csv.Error as exc:
        parse_error = str(exc)
    nonblank = [(ln, r) for ln, r in rows if not _is_blank_row(r)]
    findings = []
    header = []
    column_count = 0
    duplicate_names = []
    empty_header_count = 0
    missing_lines = []
    extra_lines = []
    empty_cell_lines = []
    valid = 0
    data = []
    if not nonblank:
        findings.append("empty file")
    else:
        header = [c.strip() for c in nonblank[0][1]]
        column_count = len(header)
        counts = Counter(header)
        duplicate_names = sorted(n for n, c in counts.items() if c > 1)
        for name in duplicate_names:
            findings.append("duplicate header: %s" % name)
        empty_header_count = sum(1 for h in header if h == "")
        if empty_header_count:
            findings.append("empty header cell")
        data = nonblank[1:]
        for lineno, row in data:
            line_findings = []
            if len(row) < column_count:
                missing_lines.append(lineno)
                line_findings.append("line %d: missing fields" % lineno)
            elif len(row) > column_count:
                extra_lines.append(lineno)
                line_findings.append("line %d: extra fields" % lineno)
            if any(c.strip() == "" for c in row):
                empty_cell_lines.append(lineno)
                line_findings.append("line %d: empty cell" % lineno)
            findings.extend(line_findings)
            if not line_findings:
                valid += 1
        if not data:
            findings.append("no data rows")
    if parse_error is not None:
        findings.append("csv parse error: %s" % parse_error)
    return {"total_lines": len(lines), "blank_lines": blank_lines,
            "header": header, "column_count": column_count,
            "duplicate_header_names": duplicate_names,
            "empty_header_count": empty_header_count,
            "data_row_count": len(data), "valid_row_count": valid,
            "missing_field_lines": missing_lines,
            "extra_field_lines": extra_lines,
            "empty_cell_lines": empty_cell_lines,
            "findings": findings, "ok": not findings}


def profile_path(path):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_csv_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--format" or arg.startswith("--format="):
            if arg == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = arg.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if arg.startswith("-"):
            print(USAGE); return 2
        files.append(arg); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
        display, prof, errors = profile_path(f)
        if errors:
            bad = True
            entry = {"path": display, "profile": None, "errors": errors}
        else:
            entry = {"path": display, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errors:
                for e in errors:
                    print("ERROR %s: %s" % (display, e))
            else:
                print("ok: %s lines=%d rows=%d valid=%d columns=%d" % (display, prof["total_lines"], prof["data_row_count"], prof["valid_row_count"], prof["column_count"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
