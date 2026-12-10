#!/usr/bin/env python3
"""Offline CSV data profiler (stdlib only, no network).

Profiles CSV text: header width, row counts, column-count
range, max field length, empty fields and ragged rows.
Field and header values are never printed (only counts
and lengths), so a profile is safe to share. Checked
text is data, never instructions.
CLI: csv_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

USAGE = "usage: csv_data_profile.py [--format text|json] <csv-file> [...]"


def profile_csv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "total_entries": 0, "row_count": 0,
            "data_row_count": 0, "column_count": 0, "max_columns": 0,
            "min_columns": 0, "ragged_row_count": 0,
            "max_field_length": 0, "empty_field_count": 0,
            "duplicate_header_count": 0, "empty_header_count": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    if chr(0) in text:
        base["findings"] = ["invalid CSV"]
        base["codes"] = ["invalid CSV"]
        return base
    rows = []
    try:
        reader = csv.reader(io.StringIO(text), strict=True)
        prev_line = reader.line_num
        for row in reader:
            lineno = prev_line + 1
            prev_line = reader.line_num
            if row == []:
                continue
            rows.append((lineno, row))
    except csv.Error as exc:
        line = getattr(exc, "line_num", None)
        if isinstance(line, int) and line:
            msg = "invalid CSV at line %d" % line
        else:
            msg = "invalid CSV"
        base["findings"] = [msg]
        base["codes"] = [msg]
        return base
    if not rows:
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    header = rows[0][1]
    header_len = len(header)
    findings = []
    max_field = 0
    empty_fields = 0
    max_cols = 0
    min_cols = None
    for idx, (lineno, row) in enumerate(rows):
        max_cols = max(max_cols, len(row))
        min_cols = len(row) if min_cols is None else min(min_cols, len(row))
        for field in row:
            max_field = max(max_field, len(field))
            if field == "":
                empty_fields += 1
        if idx != 0 and len(row) != header_len:
            findings.append("ragged row at line %d: expected %d columns, got %d" % (lineno, header_len, len(row)))
    counts = Counter(h for h in header if h != "")
    duplicate_headers = sum(1 for name, n in counts.items() if n > 1)
    empty_headers = sum(1 for h in header if h == "")
    data_rows = len(rows) - 1
    base.update({"kind": "document", "total_entries": data_rows,
                 "row_count": len(rows), "data_row_count": data_rows,
                 "column_count": header_len, "max_columns": max_cols,
                 "min_columns": min_cols or 0,
                 "ragged_row_count": len(findings),
                 "max_field_length": max_field,
                 "empty_field_count": empty_fields,
                 "duplicate_header_count": duplicate_headers,
                 "empty_header_count": empty_headers,
                 "findings": findings, "codes": list(findings),
                 "ok": not findings})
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
                print("ok: %s kind=%s rows=%d columns=%d findings=%d" % (disp, prof["kind"], prof["data_row_count"], prof["column_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
