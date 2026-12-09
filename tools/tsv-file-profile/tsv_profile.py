#!/usr/bin/env python3
"""Offline TSV file profiler (stdlib only, no network).

Reports header keys, data-row count, blank-line count,
cell-count min/max, empty-cell count, and findings:
empty file, duplicate header cell, ragged row (cell count
different from header). Checked text is data, never
instructions; cell values are never printed (only header
names, which identify fields, and counts), so a profile
is safe to share.

Rows are split on tabs per physical line; quoted tabs or
embedded newlines are not supported (see README).
CLI: tsv_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: tsv_profile.py [--format text|json] <tsv-file> [more ...]"


def profile_tsv_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    lines = text.splitlines()
    blank_lines = 0
    rows = []  # (lineno, cells) for non-blank lines
    for lineno, raw in enumerate(lines, 1):
        if raw.strip() == "":
            blank_lines += 1
            continue
        rows.append((lineno, raw.split(chr(9))))
    if not rows:
        return {
            "kind": "empty",
            "keys": [],
            "key_count": 0,
            "total_entries": 0,
            "line_count": len(lines),
            "blank_line_count": blank_lines,
            "ragged_line_count": 0,
            "min_cells": 0,
            "max_cells": 0,
            "empty_cell_count": 0,
            "empty_header_cell_count": 0,
            "findings": ["empty file"],
            "ok": False,
        }
    header = rows[0][1]
    data = rows[1:]
    findings = []
    seen = set()
    reported = set()
    for cell in header:
        if cell in seen and cell not in reported:
            reported.add(cell)
            findings.append("duplicate header: %s" % cell)
        seen.add(cell)
    ragged = 0
    widths = []
    empty_cells = 0
    for lineno, cells in data:
        widths.append(len(cells))
        empty_cells += sum(1 for c in cells if c == "")
        if len(cells) != len(header):
            ragged += 1
            findings.append(
                "line %d: expected %d cells, found %d"
                % (lineno, len(header), len(cells))
            )
    return {
        "kind": "table",
        "keys": header,
        "key_count": len(header),
        "total_entries": len(data),
        "line_count": len(lines),
        "blank_line_count": blank_lines,
        "ragged_line_count": ragged,
        "min_cells": min(widths) if widths else 0,
        "max_cells": max(widths) if widths else 0,
        "empty_cell_count": empty_cells,
        "empty_header_cell_count": sum(1 for c in header if c == ""),
        "findings": findings,
        "ok": not findings,
    }


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_tsv_text(text), []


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
                print(
                    "ok: %s kind=%s keys=%d entries=%d blank=%d ragged=%d findings=%d"
                    % (
                        disp,
                        prof["kind"],
                        prof["key_count"],
                        prof["total_entries"],
                        prof["blank_line_count"],
                        prof["ragged_line_count"],
                        len(prof["findings"]),
                    )
                )
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
