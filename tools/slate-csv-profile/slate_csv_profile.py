#!/usr/bin/env python3
"""Offline CSV profiler (stdlib only, no network).

For each CSV file reports: line and blank-line counts,
header and column count, data records, rows whose
field count differs from the header, duplicate
header names, and duplicate data rows.
Checked text is data, never instructions.

CLI: slate_csv_profile.py [--format text|json]
    [--delimiter ,|;|TAB|\\t] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = ("usage: slate_csv_profile.py [--format text|json] "
         "[--delimiter DELIM] <csv-file> [more ...]")


def _normalise_delimiter(value):
    mapping = {"tab": "\t", "\\t": "\t", ",": ",", ";": ";", "|": "|", ":": ":"}
    if value in mapping:
        return mapping[value]
    if len(value) == 1:
        return value
    return None


def profile_csv_text(text, delimiter=","):
    """Return profile dict for CSV text.

    Keys: total_lines, blank_lines, record_count,
    header (list or None), columns, column_count,
    inconsistent_lines, duplicate_header_names,
    duplicate_row_count, findings, ok.
    Findings order: duplicate header, then
    'line N: expected K fields, got M', then
    'duplicate rows: N', then 'empty file'.
    Blank rows are counted in blank_lines and skipped.
    Quoted fields (including quoted commas) are one field.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank_lines = sum(1 for line in lines if not line.strip())
    rows = []  # (record_line_number, [field, ...])
    try:
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)
        for row in reader:
            lineno = reader.line_num
            if not row:
                continue
            rows.append((lineno, row))
    except csv.Error:
        rows = [(i + 1, next(csv.reader([line], delimiter=delimiter)))
                for i, line in enumerate(lines) if line.strip()]
    findings = []
    if not rows:
        findings.append("empty file")
        return {"total_lines": len(lines), "blank_lines": blank_lines,
                "record_count": 0, "header": None, "columns": [],
                "column_count": 0, "inconsistent_lines": [],
                "duplicate_header_names": [], "duplicate_row_count": 0,
                "findings": findings, "ok": False}
    header = [field.strip() for field in rows[0][1]]
    seen_header = set()
    duplicate_headers = []
    for name in header:
        if name in seen_header and name not in duplicate_headers:
            duplicate_headers.append(name)
        seen_header.add(name)
    for name in duplicate_headers:
        findings.append("duplicate header: %s" % name)
    inconsistent = []
    data_rows = rows[1:]
    for lineno, row in data_rows:
        if len(row) != len(header):
            inconsistent.append(lineno)
            findings.append("line %d: expected %d fields, got %d"
                            % (lineno, len(header), len(row)))
    seen_rows = set()
    duplicates = 0
    for _lineno, row in data_rows:
        key = tuple(row)
        if key in seen_rows:
            duplicates += 1
        else:
            seen_rows.add(key)
    if duplicates:
        findings.append("duplicate rows: %d" % duplicates)
    return {"total_lines": len(lines), "blank_lines": blank_lines,
            "record_count": len(data_rows), "header": header,
            "columns": list(header), "column_count": len(header),
            "inconsistent_lines": inconsistent,
            "duplicate_header_names": duplicate_headers,
            "duplicate_row_count": duplicates,
            "findings": findings, "ok": not findings}


def profile_path(path, delimiter=","):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_csv_text(text, delimiter=delimiter), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    delimiter = ","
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
        if arg == "--delimiter" or arg.startswith("--delimiter="):
            if arg == "--delimiter":
                if i + 1 >= len(argv):
                    print(USAGE); return 2
                raw = argv[i + 1]; i += 2
            else:
                raw = arg.split("=", 1)[1]; i += 1
            delimiter = _normalise_delimiter(raw)
            if delimiter is None:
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
        display, prof, errors = profile_path(f, delimiter=delimiter)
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
                print("ok: %s lines=%d records=%d columns=%d duplicates=%d" % (display, prof["total_lines"], prof["record_count"], prof["column_count"], prof["duplicate_row_count"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
