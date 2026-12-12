#!/usr/bin/env python3
"""List Python keywords as deterministic CSV/JSON rows.

Stdlib-only, offline. Names come from keyword.kwlist (hard keywords)
plus keyword.softkwlist (soft keywords, Python 3.9+; empty on older
interpreters without it), unioned and sorted deterministically.
Columns derivable from those lists alone:
  name              keyword, e.g. class or match
  is_soft_keyword   true when name is in keyword.softkwlist
  is_hard_keyword   true when name is in keyword.kwlist

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import io
import json
import keyword
import sys

USAGE = "usage: keyword_rows.py [--format csv|json] [--prefix PREFIX] [--output PATH]"
COLUMNS = ["name", "is_soft_keyword", "is_hard_keyword"]


def keywords():
    soft = getattr(keyword, "softkwlist", [])
    return sorted(set(keyword.kwlist) | set(soft))


def derive(name, hard, soft):
    return {
        "name": name,
        "is_soft_keyword": name in soft,
        "is_hard_keyword": name in hard,
    }


def build_rows(hard=None, soft=None, prefix=None):
    hard_set = set(keyword.kwlist if hard is None else hard)
    if soft is None:
        soft_set = set(getattr(keyword, "softkwlist", []))
    else:
        soft_set = set(soft)
    rows = [derive(name, hard_set, soft_set) for name in sorted(hard_set | soft_set)]
    if prefix:
        rows = [r for r in rows if r["name"].startswith(prefix)]
    return rows


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["name"], _bool_cell(r["is_soft_keyword"]), _bool_cell(r["is_hard_keyword"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "keywords": rows}
    return json.dumps(payload, sort_keys=True, indent=2) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    output = None
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in ("--format", "--prefix", "--output"):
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
            prefix = value
        else:
            output = value
    return fmt, prefix, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, output = parsed
    rows = build_rows(prefix=prefix)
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
