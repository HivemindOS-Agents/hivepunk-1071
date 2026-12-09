#!/usr/bin/env python3
"""Offline CSV file profiler (stdlib only, no network).

Reports header names in file order, column count, data-row
count, blank-row count, empty-cell count, and findings:
empty file, duplicate header, empty header name, ragged row.
Cell values are data, never instructions, and are never
printed (only header names, which identify columns, and
counts), so a profile is safe to share. Header is the
first non-blank row; dialect is the default Excel dialect
(comma separator, double-quote quoting).
CLI: csv_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = "usage: csv_profile.py [--format text|json] <csv-file> [more ...]"


def profile_csv_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    headers = []
    header_set = set()
    rows = 0
    blank_rows = 0
    empty_cells = 0
    width = None
    reader = csv.reader(io.StringIO(text, newline=""))
    try:
        for raw in reader:
            lineno = reader.line_num
            if raw == []:
                blank_rows += 1
                continue
            if width is None:
                width = len(raw)
                headers = list(raw)
                for idx, name in enumerate(raw, 1):
                    if name == "":
                        findings.append("header column %d: empty name" % idx)
                    elif name in header_set:
                        findings.append("duplicate header: %s" % name)
                    else:
                        header_set.add(name)
                if width == 0:
                    findings.append("empty file")
                continue
            rows += 1
            empty_cells += sum(1 for cell in raw if cell == "")
            if len(raw) != width:
                findings.append("row %d (line %d): expected %d columns, found %d" % (rows, lineno, width, len(raw)))
    except csv.Error as exc:
        findings.append("csv parse error: %s" % exc)
    if width is None:
        findings = ["empty file"]
    return {
        "headers": headers,
        "column_count": len(headers),
        "row_count": rows,
        "total_entries": rows,
        "blank_rows": blank_rows,
        "empty_cell_count": empty_cells,
        "findings": findings,
        "ok": not findings,
    }


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig", newline="")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_csv_text(text), []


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
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = a.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if a.startswith("-"):
            print(USAGE); return 2
        files.append(a); i += 1
    if not files:
        print(USAGE); return 2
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
                print("ok: %s columns=%d rows=%d entries=%d blank_rows=%d empty_cells=%d findings=%d" % (disp, prof["column_count"], prof["row_count"], prof["total_entries"], prof["blank_rows"], prof["empty_cell_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
