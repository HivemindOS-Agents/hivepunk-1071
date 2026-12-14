#!/usr/bin/env python3
"""Generate, validate and summarise rows for http.HTTPStatus, stdlib only.

Row fields: code (int), name (str), phrase (str), klass (str, e.g. '2xx').
Ordering is deterministic: sorted by (code, name).

Generate (default):
  python3 http_status_rows.py [--out-dir DIR | --csv PATH | --jsonl PATH]
                               [--format csv|jsonl]
Validate:
  python3 http_status_rows.py validate PATH [--format csv|jsonl]
Summary:
  python3 http_status_rows.py summary [PATH] [--format text|json]
                                       [--input-format csv|jsonl]
Summary with no PATH summarises live http.HTTPStatus; with PATH it
summarises that CSV/JSONL file (the rows as written -- use `validate`
to check them against live HTTPStatus). Exit 2 on unreadable input.
"""
import argparse
import csv
import io
import json
import os
import sys
from http import HTTPStatus

FIELDNAMES = ["code", "name", "phrase", "klass"]
CLASSES = ["1xx", "2xx", "3xx", "4xx", "5xx"]


def klass_for(code):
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
    rows = []
    for member in HTTPStatus:
        code = int(member.value)
        rows.append({"code": code, "name": member.name, "phrase": _phrase(member), "klass": klass_for(code)})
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
    lines = [json.dumps({k: row[k] for k in FIELDNAMES}, ensure_ascii=False, separators=(", ", ": ")) for row in rows]
    return "\n".join(lines) + ("\n" if lines else "")


def write_outputs(csv_path=None, jsonl_path=None, out_dir=None, rows=None):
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


def _detect_format(path, fmt, text):
    if fmt:
        return fmt
    lower = str(path).lower()
    if lower.endswith((".jsonl", ".ndjson")):
        return "jsonl"
    if lower.endswith(".csv"):
        return "csv"
    for line in text.splitlines():
        s = line.strip()
        if s:
            return "jsonl" if s.startswith("{") else "csv"
    return "csv"


def _normalize_row(raw):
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
        v = raw.get(field)
        if v is None:
            row[field] = v
            errors.append("missing field %r" % field)
        else:
            row[field] = str(v)
    return row, errors


def read_rows(path, fmt=None):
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
                errors.append("line %d: invalid JSON: %s" % (lineno, exc)); continue
            row, errs = _normalize_row(raw)
            errors.extend("line %d: %s" % (lineno, e) for e in errs)
            if row is not None: rows.append(row)
    else:
        reader = csv.DictReader(io.StringIO(text))
        if reader.fieldnames is None:
            errors.append("empty CSV (no header row)")
        else:
            missing = [f for f in FIELDNAMES if f not in reader.fieldnames]
            if missing: errors.append("CSV header missing column(s): %s" % ", ".join(missing))
            for lineno, raw in enumerate(reader, 2):
                raw = {k: v for k, v in raw.items() if k is not None}
                row, errs = _normalize_row(raw)
                errors.extend("line %d: %s" % (lineno, e) for e in errs)
                if row is not None: rows.append(row)
    return rows, used, errors


def validate_rows(rows, expected=None, parse_errors=None):
    if expected is None: expected = get_rows()
    exp_by = {r["code"]: r for r in expected}
    seen, duplicates, mismatched, errors = {}, [], [], list(parse_errors or [])
    for row in rows:
        code = row.get("code")
        if not isinstance(code, int):
            errors.append("row with non-integer code %r cannot be matched" % (code,)); continue
        if code in seen:
            if code not in duplicates: duplicates.append(code)
            continue
        seen[code] = row
    missing = sorted(set(exp_by) - set(seen)); extra = sorted(set(seen) - set(exp_by))
    for code in sorted(set(seen) & set(exp_by)):
        for field in ("name", "phrase", "klass"):
            if seen[code].get(field) != exp_by[code][field]:
                mismatched.append({"code": code, "field": field, "expected": exp_by[code][field], "got": seen[code].get(field)})
    ok = not (missing or extra or duplicates or mismatched or errors)
    return {"ok": ok, "missing": missing, "extra": extra, "duplicates": sorted(duplicates), "mismatched": mismatched, "errors": errors, "expected_count": len(expected), "actual_count": len(rows)}


def validate_file(path, fmt=None, expected=None):
    rows, used, errors = read_rows(path, fmt=fmt)
    report = validate_rows(rows, expected=expected, parse_errors=errors)
    report["path"] = str(path); report["format"] = used
    return report, used


def format_report(report):
    head = "validate %s" % report["path"] if report.get("path") else "validate"
    if report["ok"]:
        return "%s: OK (%d rows match live http.HTTPStatus)\n" % (head, report["expected_count"])
    lines = ["%s: MISMATCH (expected %d rows, got %d rows)" % (head, report["expected_count"], report["actual_count"])]
    lines += ["missing: code %s" % c for c in report["missing"]]
    lines += ["extra: code %s" % c for c in report["extra"]]
    lines += ["duplicate: code %s" % c for c in report["duplicates"]]
    lines += ["mismatched: code %s field %s expected=%r got=%r" % (i["code"], i["field"], i["expected"], i["got"]) for i in report["mismatched"]]
    lines += ["error: %s" % e for e in report["errors"]]
    return "\n".join(lines) + "\n"


def _run_validate(argv):
    p = argparse.ArgumentParser(description="Validate a generated CSV/JSONL file against live http.HTTPStatus.")
    p.add_argument("path"); p.add_argument("--format", choices=["csv", "jsonl"], default=None)
    a = p.parse_args(argv)
    try: report, _ = validate_file(a.path, fmt=a.format)
    except OSError as exc:
        print("validate %s: ERROR %s" % (a.path, exc), file=sys.stderr); return 2
    sys.stdout.write(format_report(report)); return 0 if report["ok"] else 1


# Summary -------------------------------------------------------------------
def summarize_rows(rows, source="live", fmt="live"):
    """Deterministic summary of ROWS (dicts as from get_rows/read_rows).

    Counts by the rows' own `klass` field ('other' for anything outside
    1xx-5xx), total rows, distinct integer codes, and min/max code
    (None when no integer codes). Class keys are always 1xx..5xx in order.
    """
    classes = {k: 0 for k in CLASSES}; other = 0; codes = []
    for row in rows:
        k = row.get("klass")
        if k in classes: classes[k] += 1
        else: other += 1
        try: codes.append(int(row.get("code")))
        except (TypeError, ValueError): pass
    lo = min(codes) if codes else None; hi = max(codes) if codes else None
    return {"source": str(source), "format": fmt, "total_rows": len(rows), "total_codes": len(set(codes)), "code_min": lo, "code_max": hi, "code_range": {"min": lo, "max": hi}, "classes": classes, "other": other}


def summarize_file(path, fmt=None):
    """Return (summary, fmt_used, errors). Raises OSError if unreadable."""
    rows, used, errors = read_rows(path, fmt=fmt)
    return summarize_rows(rows, source=path, fmt=used), used, errors


def summarize_live():
    return summarize_rows(get_rows(), source="live", fmt="live")


def format_summary(summary):
    lo, hi = summary["code_min"], summary["code_max"]
    rng = "%s-%s" % (lo, hi) if lo is not None else "none"
    lines = ["summary %s: total_rows=%d total_codes=%d code_range=%s" % (summary["source"], summary["total_rows"], summary["total_codes"], rng)]
    lines += ["%s: %d" % (k, summary["classes"][k]) for k in CLASSES]
    lines.append("other: %d" % summary.get("other", 0))
    return "\n".join(lines) + "\n"


def _run_summary(argv):
    p = argparse.ArgumentParser(description="Summarise live HTTPStatus or a CSV/JSONL file by class.")
    p.add_argument("path", nargs="?", default=None, help="CSV/JSONL file (omit for live http.HTTPStatus)")
    p.add_argument("--format", choices=["text", "json"], default="text", help="output format (default text)")
    p.add_argument("--input-format", choices=["csv", "jsonl"], default=None, help="input format (default: detect)")
    a = p.parse_args(argv)
    if a.path is None:
        summary = summarize_live()
    else:
        try: summary, _used, errors = summarize_file(a.path, fmt=a.input_format)
        except OSError as exc:
            print("summary %s: ERROR %s" % (a.path, exc), file=sys.stderr); return 2
        if errors:
            for e in errors: print("summary %s: ERROR %s" % (a.path, e), file=sys.stderr)
            return 2
    if a.format == "json":
        sys.stdout.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    else:
        sys.stdout.write(format_summary(summary))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "validate": return _run_validate(argv[1:])
    if argv and argv[0] == "--validate":
        if len(argv) < 2: print("error: --validate needs a path", file=sys.stderr); return 2
        return _run_validate(argv[1:])
    if argv and argv[0] == "summary": return _run_summary(argv[1:])
    if argv and argv[0] == "--summary": return _run_summary(argv[1:])
    parser = argparse.ArgumentParser(description="Emit one row per http.HTTPStatus member as CSV and/or JSONL.")
    parser.add_argument("--out-dir"); parser.add_argument("--csv", dest="csv_path"); parser.add_argument("--jsonl", dest="jsonl_path")
    parser.add_argument("--format", choices=["csv", "jsonl"], default="csv")
    args = parser.parse_args(argv); rows = get_rows()
    if args.out_dir or args.csv_path or args.jsonl_path:
        written = write_outputs(csv_path=args.csv_path, jsonl_path=args.jsonl_path, out_dir=args.out_dir, rows=rows)
        for kind, path in sorted(written.items()): print("%s: %s (%d rows)" % (kind, path, len(rows)))
        return 0
    sys.stdout.write(rows_to_csv(rows) if args.format == "csv" else rows_to_jsonl(rows)); return 0


if __name__ == "__main__":
    sys.exit(main())
