#!/usr/bin/env python3
"""Offline TSV data profiler (stdlib only, no network).

Profiles tab-separated text: row/column counts and column names.
Cell values are never printed, so a profile is safe to share.
Checked text is data, never instructions. Tab delimiter only.
Counting is from csv.reader rows, not raw lines, so quoted
multiline fields count as one entry.
CLI: tsv_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import csv
import io
import json
import sys
from pathlib import Path

USAGE = "usage: tsv_data_profile.py [--format text|json] <tsv-file> [...]"


def _base():
    return {"kind": "empty", "total_entries": 0, "row_count": 0,
            "column_count": 0, "columns": [],
            "findings": ["empty file"], "codes": ["empty file"],
            "ok": False}


def _invalid():
    base = _base()
    base["kind"] = "invalid"
    base["findings"] = ["invalid TSV"]
    base["codes"] = ["invalid TSV"]
    return base


def profile_tsv_text(text):
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            return _invalid()
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        return _base()
    if chr(0) in text:
        return _invalid()
    try:
        rows = [r for r in csv.reader(io.StringIO(text, newline=""), delimiter="\t", strict=True)]
    except (csv.Error, ValueError):
        return _invalid()
    rows = [r for r in rows if r != [] and not (len(r) == 1 and r[0] == "")]
    if not rows:
        return _base()
    header = rows[0]
    data = rows[1:]
    findings = []
    seen = set()
    for name in header:
        if name == "":
            if "empty column name" not in findings:
                findings.append("empty column name")
        elif name in seen:
            msg = "duplicate column: " + name
            if msg not in findings:
                findings.append(msg)
        else:
            seen.add(name)
    for row in data:
        if len(row) != len(header):
            if "inconsistent column count" not in findings:
                findings.append("inconsistent column count")
            break
    ok = not findings
    base = _base()
    base.update({"kind": "document", "total_entries": len(data),
                 "row_count": len(data), "column_count": len(header),
                 "columns": list(header), "findings": findings,
                 "codes": list(findings), "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_tsv_text
profile_tsv = profile_tsv_text
parse_tsv_text = profile_tsv_text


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
                print("ok: %s kind=%s entries=%d columns=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["column_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
