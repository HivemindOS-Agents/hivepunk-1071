#!/usr/bin/env python3
"""Offline CSV file profiler (stdlib only, no network).

Reports headers in order, column count, distinct header count,
total data rows (blank lines ignored), duplicate and empty
headers, ragged rows (row width != header width), empty-cell
count, and max header/cell lengths. Findings: empty file,
empty/duplicate header, ragged row, invalid CSV (as reported
by the csv module in strict mode). Cell values are never
printed (only headers, which identify fields, and counts/
lengths), so a profile is safe to share. Delimiter: comma,
or tab when the first non-blank line contains a tab and no
comma. A UTF-8 BOM is stripped.
CLI: csv_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = "usage: csv_file_profile.py [--format text|json] <csv-file> [more ...]"


def _base():
    return {"kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
            "column_count": 0, "duplicate_headers": [], "empty_header_count": 0,
            "ragged_rows": [], "empty_cell_count": 0, "max_header_length": 0,
            "max_cell_length": 0, "delimiter": ",", "findings": [], "ok": False}


def profile_csv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = _base()
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    first = next((ln for ln in text.splitlines() if ln.strip()), "")
    delim = chr(9) if (chr(9) in first and "," not in first) else ","
    base["delimiter"] = delim
    try:
        reader = csv.reader(io.StringIO(text), delimiter=delim, strict=True)
        rows = [(reader.line_num, row) for row in reader]
    except csv.Error as exc:
        base["kind"] = "invalid"
        base["findings"] = ["invalid csv: %s" % exc]
        return base
    # Drop blank physical rows (csv yields [] for blank lines).
    rows = [(n, r) for n, r in rows if r != []]
    if not rows:
        base["findings"] = ["empty file"]
        return base
    headers = rows[0][1]
    findings = []
    seen = set()
    duplicates = []
    empty_headers = 0
    for idx, h in enumerate(headers, 1):
        if h == "":
            empty_headers += 1
            findings.append("empty header at column %d" % idx)
        elif h in seen and h not in duplicates:
            duplicates.append(h)
        else:
            seen.add(h)
    for h in duplicates:
        findings.append("duplicate header: %s" % h)
    ragged = []
    empty_cells = 0
    max_cell = 0
    for lineno, row in rows[1:]:
        if len(row) != len(headers):
            ragged.append(lineno)
            findings.append("line %d: ragged row (expected %d cells, got %d)" % (lineno, len(headers), len(row)))
        empty_cells += sum(1 for c in row if c == "")
        if row:
            max_cell = max(max_cell, max(len(c) for c in row))
    base.update({"kind": "document", "keys": list(headers), "key_count": len(set(headers)),
                 "total_entries": len(rows) - 1, "column_count": len(headers),
                 "duplicate_headers": duplicates, "empty_header_count": empty_headers,
                 "ragged_rows": ragged, "empty_cell_count": empty_cells,
                 "max_header_length": max((len(h) for h in headers), default=0),
                 "max_cell_length": max_cell, "findings": findings,
                 "ok": not findings})
    return base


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
    fmt = "text"; files = []; i = 0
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
    bad = False; results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True; results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s columns=%d rows=%d findings=%d" % (disp, prof["kind"], prof["column_count"], prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
