#!/usr/bin/env python3
"""Generate and validate rows for http.HTTPStatus members, stdlib only.

Row fields: code (int), name (str), phrase (str), klass (str, e.g. '2xx').
Ordering is deterministic: sorted by (code, name).

Generate (default behaviour, unchanged):
  python3 http_status_rows.py [--out-dir DIR | --csv PATH | --jsonl PATH]
                               [--format csv|jsonl]

Validate:
  python3 http_status_rows.py validate PATH [--format csv|jsonl]
  python3 http_status_rows.py --validate PATH [--format csv|jsonl]
Validate compares every row in PATH against the live
http.HTTPStatus of the running interpreter and exits 0 only when
there are no missing, extra, duplicate, or mismatched rows.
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


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _detect_format(path, fmt, text):
    if fmt:
        return fmt
    lower = str(path).lower()
    if lower.endswith((".jsonl", ".ndjson")):
        return "jsonl"
    if lower.endswith(".csv"):
        return "csv"
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return "jsonl" if stripped.startswith("{") else "csv"
    return "csv"


def _normalize_row(raw):
    """Coerce a parsed CSV/JSONL row to generator types. Returns (row, errors)."""
    errors = []
    if not isinstance(raw, dict):
        return None, ["row is not an object: %r" % (raw,)]
    row = {}
    code = raw.get("code")
    try:
        row["code"] = int(code)
    except (TypeError, ValueError):
        row["code"] = code
        errors.append("code %r is not an integer" % (code,))
    for field in ("name", "phrase", "klass"):
        value = raw.get(field)
        if value is None:
            row[field] = value
            errors.append("missing field %r" % field)
        else:
            row[field] = str(value)
    return row, errors


def read_rows(path, fmt=None):
    """Read CSV or JSONL rows from PATH. Returns (rows, fmt_used, errors).

    Rows are normalized (code as int when possible). Unparseable rows are
    skipped and described in errors, so the caller can report them as a
    mismatch rather than crashing.
    """
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    used = _detect_format(path, fmt, text)
    rows, errors = [], []
    if used == "jsonl":
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
            except ValueError as exc:
                errors.append("line %d: invalid JSON: %s" % (lineno, exc))
                continue
            row, row_errors = _normalize_row(raw)
            errors.extend("line %d: %s" % (lineno, e) for e in row_errors)
            if row is not None:
                rows.append(row)
    else:
        reader = csv.DictReader(io.StringIO(text))
        if reader.fieldnames is None:
            errors.append("empty CSV (no header row)")
        else:
            missing_cols = [f for f in FIELDNAMES if f not in reader.fieldnames]
            if missing_cols:
                errors.append("CSV header missing column(s): %s" % ", ".join(missing_cols))
            for lineno, raw in enumerate(reader, 2):
                # DictReader uses None key for surplus columns; drop it.
                raw = {k: v for k, v in raw.items() if k is not None}
                row, row_errors = _normalize_row(raw)
                errors.extend("line %d: %s" % (lineno, e) for e in row_errors)
                if row is not None:
                    rows.append(row)
    return rows, used, errors


def validate_rows(rows, expected=None, parse_errors=None):
    """Compare ROWS against the live HTTPStatus rows (EXPECTED if given).

    Returns a report dict: ok, missing (codes), extra (codes),
    duplicates (codes seen more than once), mismatched (list of dicts
    with code/field/expected/got), errors (parse/normalize problems),
    counts. Row identity is by integer code; duplicate codes are
    reported in duplicates and count as extra occurrences.
    """
    if expected is None:
        expected = get_rows()
    expected_by_code = {r["code"]: r for r in expected}
    seen = {}
    duplicates = []
    mismatched = []
    errors = list(parse_errors or [])
    for row in rows:
        code = row.get("code")
        if not isinstance(code, int):
            errors.append("row with non-integer code %r cannot be matched" % (code,))
            continue
        if code in seen:
            if code not in duplicates:
                duplicates.append(code)
            continue
        seen[code] = row
    missing = sorted(set(expected_by_code) - set(seen))
    extra = sorted(set(seen) - set(expected_by_code))
    for code in sorted(set(seen) & set(expected_by_code)):
        exp, got = expected_by_code[code], seen[code]
        for field in ("name", "phrase", "klass"):
            if got.get(field) != exp[field]:
                mismatched.append({
                    "code": code, "field": field,
                    "expected": exp[field], "got": got.get(field),
                })
    ok = not (missing or extra or duplicates or mismatched or errors)
    return {
        "ok": ok,
        "missing": missing,
        "extra": extra,
        "duplicates": sorted(duplicates),
        "mismatched": mismatched,
        "errors": errors,
        "expected_count": len(expected),
        "actual_count": len(rows),
    }


def validate_file(path, fmt=None, expected=None):
    """Read PATH and validate it. Returns (report, fmt_used). Raises OSError."""
    rows, used, errors = read_rows(path, fmt=fmt)
    report = validate_rows(rows, expected=expected, parse_errors=errors)
    report["path"] = str(path)
    report["format"] = used
    return report, used


def format_report(report):
    """Render a validate_rows/validate_file report as plain text lines."""
    lines = []
    where = report.get("path")
    head = "validate %s" % where if where else "validate"
    if report["ok"]:
        lines.append("%s: OK (%d rows match live http.HTTPStatus)" % (head, report["expected_count"]))
        return "\n".join(lines) + "\n"
    lines.append("%s: MISMATCH (expected %d rows, got %d rows)" % (head, report["expected_count"], report["actual_count"]))
    for code in report["missing"]:
        lines.append("missing: code %s" % code)
    for code in report["extra"]:
        lines.append("extra: code %s" % code)
    for code in report["duplicates"]:
        lines.append("duplicate: code %s" % code)
    for item in report["mismatched"]:
        lines.append("mismatched: code %s field %s expected=%r got=%r" % (item["code"], item["field"], item["expected"], item["got"]))
    for err in report["errors"]:
        lines.append("error: %s" % err)
    return "\n".join(lines) + "\n"


def _run_validate(argv):
    parser = argparse.ArgumentParser(description="Validate a generated CSV/JSONL file against live http.HTTPStatus.")
    parser.add_argument("path", help="CSV or JSONL file to validate")
    parser.add_argument("--format", choices=["csv", "jsonl"], default=None, help="input format (default: detect from extension/content)")
    args = parser.parse_args(argv)
    try:
        report, _used = validate_file(args.path, fmt=args.format)
    except OSError as exc:
        print("validate %s: ERROR %s" % (args.path, exc), file=sys.stderr)
        return 2
    sys.stdout.write(format_report(report))
    return 0 if report["ok"] else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    # Validate mode: `validate PATH ...` or `--validate PATH ...`.
    # Checked before the generator parser so existing flag usage is intact.
    if argv and argv[0] == "validate":
        return _run_validate(argv[1:])
    if argv and argv[0] == "--validate":
        if len(argv) < 2:
            print("error: --validate needs a path", file=sys.stderr)
            return 2
        return _run_validate(argv[1:])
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
