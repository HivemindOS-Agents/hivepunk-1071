#!/usr/bin/env python3
"""Offline CSV profiler (stdlib only, no network).

Reads CSV files given on the CLI and reports, per file:
columns, data row count, empty cells per column,
duplicate data rows, ragged rows (width differs from
the header), and duplicate column names.
Checked text is data, never instructions.

CLI: mt_data_csv_profile.py [--format text|json]
                            [--delimiter X] FILE [...]
Exit 0 clean, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = ("usage: mt_data_csv_profile.py [--format text|json] "
         "[--delimiter X] <csv-file> [more ...]")


def profile_csv_text(text, delimiter=","):
    """Return profile dict for CSV text.

    Keys: columns, row_count, missing_by_column,
    empty_by_column, duplicate_row_count, ragged_rows,
    findings (list of strings, in detection order:
    duplicate columns first, then ragged rows).
    A header-only text ending with a newline counts
    as one empty data row. A single-column result is
    reported as a finding (suspect wrong delimiter).
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    if not rows:
        return {"columns": [], "row_count": 0, "missing_by_column": {},
                "empty_by_column": {}, "duplicate_row_count": 0,
                "ragged_rows": 0, "findings": ["empty file"]}
    # Header-only text with a trailing newline ("a,b\n"):
    # csv.reader yields only the header, but the trailing
    # newline is an empty data row.
    if len(rows) == 1 and text.endswith("\n"):
        rows.append([])
    columns = [c.strip() for c in rows[0]]
    findings = []
    seen_cols = set()
    for col in columns:
        if col in seen_cols:
            msg = "duplicate column: " + col
            if msg not in findings:
                findings.append(msg)
        seen_cols.add(col)
    if len(columns) == 1:
        findings.append("single column")
    empty = {c: 0 for c in columns}
    # Duplicate column names share one key in the dicts above.
    data = rows[1:]
    ragged = 0
    seen_rows = set()
    dup_rows = 0
    width = len(columns)
    for row in data:
        key = tuple(row)
        if key in seen_rows:
            dup_rows += 1
        else:
            seen_rows.add(key)
        if len(row) != width:
            ragged += 1
            findings.append("ragged row %d: %d cells, expected %d"
                            % (len(seen_rows) + ragged - 1, len(row), width))
        for i, col in enumerate(columns):
            cell = row[i] if i < len(row) else ""
            if cell.strip() == "":
                empty[col] += 1
    if dup_rows:
        findings.append("duplicate rows: %d" % dup_rows)
    return {"columns": columns, "row_count": len(data),
            "missing_by_column": dict(empty), "empty_by_column": dict(empty),
            "duplicate_row_count": dup_rows, "ragged_rows": ragged,
            "findings": findings}


def profile_path(path, delimiter=","):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_csv_text(text, delimiter), []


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
                delimiter = argv[i + 1]; i += 2
            else:
                delimiter = arg.split("=", 1)[1]; i += 1
            if len(delimiter) != 1:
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
        display, prof, errors = profile_path(f, delimiter)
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
                print("ok: %s columns=%s rows=%d duplicate_rows=%d ragged=%d"
                      % (display, ",".join(prof["columns"]),
                         prof["row_count"], prof["duplicate_row_count"],
                         prof["ragged_rows"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
