#!/usr/bin/env python3
"""Offline CSV data profiler (stdlib only, no network).

Profiles CSV text: header row, data rows, blank rows and
ragged rows. Reports kind (document/empty), headers,
column_count, row_count/total_entries, blank_rows,
total/max cell lengths, and findings for empty file,
empty or duplicate header, blank row and ragged row.
Cell values are never printed (only counts and lengths),
so a profile is safe to share. Checked text is data,
never instructions.
CLI: csv_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = "usage: csv_data_profile.py [--format text|json] <csv-file> [...]"


def profile_csv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "headers": [], "column_count": 0,
            "row_count": 0, "total_entries": 0, "blank_rows": 0,
            "total_cell_chars": 0, "max_cell_length": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    findings = []
    rows = list(csv.reader(io.StringIO(text)))
    headers = []
    col_count = 0
    data_rows = 0
    blank_rows = 0
    total_chars = 0
    max_len = 0
    seen_header = False
    for lineno, row in enumerate(rows, 1):
        cells = [c.strip() for c in row]
        if not seen_header:
            # First non-blank row is the header.
            if all(c == "" for c in cells):
                blank_rows += 1
                findings.append("line %d: blank row" % lineno)
                continue
            seen_header = True
            headers = cells
            col_count = len(cells)
            seen = set()
            for idx, h in enumerate(cells, 1):
                if h == "":
                    findings.append("line %d: empty header at column %d" % (lineno, idx))
                elif h in seen:
                    findings.append("line %d: duplicate header: %s" % (lineno, h))
                seen.add(h)
                total_chars += len(h)
                max_len = max(max_len, len(h))
            continue
        if all(c == "" for c in cells):
            blank_rows += 1
            findings.append("line %d: blank row" % lineno)
            continue
        data_rows += 1
        if len(cells) != col_count:
            findings.append("line %d: ragged row: %d cells, expected %d" % (lineno, len(cells), col_count))
        for c in cells:
            total_chars += len(c)
            max_len = max(max_len, len(c))
    if not seen_header:
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        base["blank_rows"] = blank_rows
        return base
    base.update({"kind": "document", "headers": headers,
                 "column_count": col_count, "row_count": data_rows,
                 "total_entries": data_rows, "blank_rows": blank_rows,
                 "total_cell_chars": total_chars,
                 "max_cell_length": max_len,
                 "findings": findings, "codes": list(findings),
                 "ok": not findings})
    return base


profile_text = profile_csv_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig", newline="")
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
                print("ok: %s kind=%s rows=%d cols=%d findings=%d"
                      % (disp, prof["kind"], prof["total_entries"],
                         prof["column_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
