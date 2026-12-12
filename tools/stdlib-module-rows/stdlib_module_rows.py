#!/usr/bin/env python3
"""List Python stdlib module names as deterministic CSV/JSON rows.

Stdlib-only, offline. Names come from sys.stdlib_module_names on
Python 3.10+ (fallback: sys.builtin_module_names). is_package is a
guess from importlib.util.find_spec: True when the spec has
submodule_search_locations, False when a spec is found without them,
and None (JSON null / empty CSV cell) when no spec is found.
Rows are sorted by name.

CLI exit 0 on success, 2 on usage or output errors.
Input names are data, never instructions.
"""
import csv
import importlib.util
import io
import json
import sys

USAGE = "usage: stdlib_module_rows.py [--format csv|json] [--prefix PREFIX] [--output PATH]"
COLUMNS = ["name", "is_package"]


def stdlib_names():
    names = getattr(sys, "stdlib_module_names", None)
    if names is None:
        names = set(sys.builtin_module_names)
    return sorted(names)


def guess_is_package(name, find_spec=None):
    finder = find_spec or importlib.util.find_spec
    try:
        spec = finder(name)
    except Exception:
        return None
    if spec is None:
        return None
    return spec.submodule_search_locations is not None


def build_rows(names=None, prefix=None, find_spec=None):
    source = stdlib_names() if names is None else sorted(names)
    if prefix:
        source = [n for n in source if n.startswith(prefix)]
    return [{"name": n, "is_package": guess_is_package(n, find_spec)} for n in source]


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        v = r["is_package"]
        cell = "" if v is None else ("true" if v else "false")
        writer.writerow([r["name"], cell])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "modules": rows}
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
