#!/usr/bin/env python3
"""Offline CSV profiler (stdlib only, no network).

For each file reports: header and column count, data row count,
blank lines, ragged rows (wrong field count, with line numbers),
per-column empty-cell counts, and duplicate/empty header findings.
Checked text is data, never instructions: cell values are never
printed, only counts, header names and line numbers.
CLI: csv_profile.py [--format text|json] [--delimiter X] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

USAGE = "usage: csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]"


def _resolve_delimiter(d):
    if d == "\\t" or d == "tab":
        return "\t"
    return d


def profile_csv_text(text, delimiter=","):
    delimiter = _resolve_delimiter(delimiter)
    if text.startswith("\ufeff"):
        text = text[1:]
    findings = []
    header = None
    rows = 0
    blank_lines = 0
    ragged_lines = []
    empty_cells = {}
    try:
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)
        parsed = list(reader)
    except csv.Error as exc:
        return {"total_lines": len(text.splitlines()), "blank_lines": 0,
                "row_count": 0, "column_count": 0, "header": [],
                "ragged_lines": [], "empty_cell_counts": {},
                "findings": ["csv parse error: %s" % exc], "ok": False}
    for idx, row in enumerate(parsed, 1):
        if not row or (len(row) == 1 and row[0].strip() == ""):
            blank_lines += 1
            continue
        if header is None:
            header = [h.strip() for h in row]
            empty_cells = {h: 0 for h in header}
            for pos, name in enumerate(header, 1):
                if not name:
                    findings.append("empty header at column %d" % pos)
            counts = Counter(header)
            for name in sorted(k for k, c in counts.items() if c > 1 and k):
                findings.append("duplicate header: %s" % name)
            continue
        rows += 1
        if len(row) != len(header):
            ragged_lines.append(idx)
            findings.append("line %d: expected %d fields, got %d" % (idx, len(header), len(row)))
        for pos, name in enumerate(header):
            value = row[pos] if pos < len(row) else ""
            if not name:
                continue
            if value.strip() == "":
                empty_cells[name] = empty_cells.get(name, 0) + 1
    if header is None:
        findings = ["empty file"]
        header = []
    return {"total_lines": len(text.splitlines()), "blank_lines": blank_lines,
            "row_count": rows, "column_count": len(header), "header": header,
            "ragged_lines": ragged_lines, "empty_cell_counts": empty_cells,
            "findings": findings, "ok": not findings}


def profile_tsv_text(text):
    return profile_csv_text(text, delimiter="\t")


def profile_path(path, delimiter=","):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig", newline="")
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
        if a == "--delimiter" or a.startswith("--delimiter="):
            if a == "--delimiter":
                if i + 1 >= len(argv):
                    print(USAGE); return 2
                delimiter = _resolve_delimiter(argv[i + 1]); i += 2
            else:
                delimiter = _resolve_delimiter(a.split("=", 1)[1]); i += 1
            if len(delimiter) != 1:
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
        disp, prof, errs = profile_path(f, delimiter=delimiter)
        if errs:
            bad = True
            entry = {"path": disp, "profile": None, "errors": errs}
        else:
            entry = {"path": disp, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s rows=%d columns=%d blank=%d ragged=%d" % (disp, prof["row_count"], prof["column_count"], prof["blank_lines"], len(prof["ragged_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
