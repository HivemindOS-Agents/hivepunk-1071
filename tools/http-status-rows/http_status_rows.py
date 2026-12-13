#!/usr/bin/env python3
"""Generate one row per http.HTTPStatus member, stdlib only.

Row fields: code (int), name (str), phrase (str), klass (str, e.g. '2xx').
Ordering is deterministic: sorted by (code, name).
"""
import argparse
import csv
import io
import json
import os
import sys
from http import HTTPStatus

FIELDNAMES = ["code", "name", "phrase", "klass"]


def klass_for(code):
    """Derive the status class label for a code, e.g. 404 -> '4xx'."""
    return "%dxx" % (int(code) // 100)


def _phrase(member):
    phrase = getattr(member, "phrase", None)
    if phrase:
        return str(phrase)
    description = getattr(member, "description", None)
    if description:
        return str(description)
    return str(member.name).replace("_", " ").title()


def get_rows():
    """Return a list of dict rows, one per HTTPStatus member, sorted."""
    rows = []
    for member in HTTPStatus:
        code = int(member.value)
        rows.append({
            "code": code,
            "name": member.name,
            "phrase": _phrase(member),
            "klass": klass_for(code),
        })
    rows.sort(key=lambda r: (r["code"], r["name"]))
    return rows


def rows_to_csv(rows=None):
    if rows is None:
        rows = get_rows()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDNAMES, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row[k] for k in FIELDNAMES})
    return buf.getvalue()


def rows_to_jsonl(rows=None):
    if rows is None:
        rows = get_rows()
    lines = []
    for row in rows:
        ordered = {k: row[k] for k in FIELDNAMES}
        lines.append(json.dumps(ordered, ensure_ascii=False, separators=(", ", ": ")))
    return "\n".join(lines) + ("\n" if lines else "")


def write_outputs(csv_path=None, jsonl_path=None, out_dir=None, rows=None):
    """Write CSV and/or JSONL files. Returns dict of paths written."""
    if rows is None:
        rows = get_rows()
    written = {}
    if out_dir is not None:
        os.makedirs(out_dir, exist_ok=True)
        csv_path = csv_path or os.path.join(out_dir, "http_status.csv")
        jsonl_path = jsonl_path or os.path.join(out_dir, "http_status.jsonl")
    if csv_path:
        with open(csv_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(rows_to_csv(rows))
        written["csv"] = csv_path
    if jsonl_path:
        with open(jsonl_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(rows_to_jsonl(rows))
        written["jsonl"] = jsonl_path
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description="Emit one row per http.HTTPStatus member as CSV and/or JSONL.")
    parser.add_argument("--out-dir", help="write http_status.csv and http_status.jsonl in this directory")
    parser.add_argument("--csv", dest="csv_path", help="write CSV to this path")
    parser.add_argument("--jsonl", dest="jsonl_path", help="write JSONL to this path")
    parser.add_argument("--format", choices=["csv", "jsonl"], default="csv", help="stdout format when no file is requested (default csv)")
    args = parser.parse_args(argv)
    rows = get_rows()
    if args.out_dir or args.csv_path or args.jsonl_path:
        written = write_outputs(csv_path=args.csv_path, jsonl_path=args.jsonl_path, out_dir=args.out_dir, rows=rows)
        for kind, path in sorted(written.items()):
            print("%s: %s (%d rows)" % (kind, path, len(rows)))
        return 0
    sys.stdout.write(rows_to_csv(rows) if args.format == "csv" else rows_to_jsonl(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
