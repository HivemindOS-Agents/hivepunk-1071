#!/usr/bin/env python3
"""List HTTP status codes as deterministic CSV/JSON rows.

Stdlib-only, offline. Codes and names come from http.client.responses
and are sorted numerically. Columns derivable from the code alone:
  code       numeric status code, e.g. 404
  name       reason phrase from http.client.responses, e.g. Not Found
  category   1xx/2xx/3xx/4xx/5xx for 100-599, else unknown
  is_error   true for 4xx and 5xx (400-599)

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import http.client
import io
import json
import sys

USAGE = "usage: http_status_rows.py [--format csv|json] [--prefix PREFIX] [--min-code N] [--output PATH]"
COLUMNS = ["code", "name", "category", "is_error"]


def status_codes():
    return sorted(http.client.responses)


def derive(code, name):
    if 100 <= code <= 599:
        category = "%dxx" % (code // 100)
    else:
        category = "unknown"
    return {
        "code": code,
        "name": name,
        "category": category,
        "is_error": 400 <= code <= 599,
    }


def build_rows(mapping=None, prefix=None, min_code=None):
    source = http.client.responses if mapping is None else mapping
    rows = [derive(int(code), source[code]) for code in sorted(source, key=lambda c: int(c))]
    if prefix is not None and prefix != "":
        p = str(prefix)
        rows = [r for r in rows if str(r["code"]).startswith(p)]
    if min_code is not None:
        rows = [r for r in rows if r["code"] >= min_code]
    return rows


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["code"], r["name"], r["category"], _bool_cell(r["is_error"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "statuses": rows}
    return json.dumps(payload, sort_keys=True, indent=2) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    min_code = None
    output = None
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in ("--format", "--prefix", "--min-code", "--output"):
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is None:
            return None
        if not value:
            return None
        if matched == "--format":
            if value not in ("csv", "json"):
                return None
            fmt = value
        elif matched == "--prefix":
            if not value.isdigit():
                return None
            prefix = value
        elif matched == "--min-code":
            try:
                min_code = int(value)
            except ValueError:
                return None
        else:
            output = value
    return fmt, prefix, min_code, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, min_code, output = parsed
    rows = build_rows(prefix=prefix, min_code=min_code)
    text = render(rows, fmt)
    try:
        if output:
            with open(output, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
