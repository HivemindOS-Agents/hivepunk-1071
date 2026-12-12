#!/usr/bin/env python3
"""List errno.errorcode names as deterministic CSV/JSON rows.

Stdlib-only, offline. Default data comes from errno.errorcode
(code -> name), sorted numerically by code. Columns derivable
without network:
  code                 integer errno code, e.g. 2
  name                 errno name, e.g. ENOENT
  is_alias             true when more than one distinct errno
                       constant name maps to this code (real data:
                       names found in the errno module; injected
                       alias_source for fake data)
  is_nonblocking_alias true for EAGAIN / EWOULDBLOCK, the classic
                       non-blocking alias pair when both exist
  alias_count          number of distinct names for this code
                       (at least 1 for rows from the real map)

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import errno
import io
import json
import sys

USAGE = "usage: errno_rows.py [--format csv|json] [--prefix PREFIX] [--min-code N] [--output PATH]"
COLUMNS = ["code", "name", "is_alias", "is_nonblocking_alias", "alias_count"]
NONBLOCKING = {"EAGAIN", "EWOULDBLOCK"}


def derive(code, name, alias_count=1):
    return {
        "code": code,
        "name": name,
        "is_alias": alias_count > 1,
        "is_nonblocking_alias": name in NONBLOCKING,
        "alias_count": alias_count,
    }


def _real_alias_source():
    # name -> code for uppercase int constants in the errno module.
    source = {}
    for key, value in vars(errno).items():
        if isinstance(value, int) and key.isupper() and not key.islower():
            source[key] = value
    return source


def build_rows(mapping=None, prefix=None, min_code=None, alias_source=None):
    real = mapping is None
    source = errno.errorcode if real else mapping
    if alias_source is None:
        aliases = _real_alias_source() if real else {}
    else:
        aliases = alias_source
    counts = {}
    for name, code in aliases.items():
        counts.setdefault(code, set()).add(name)
    for code, name in source.items():
        counts.setdefault(code, set()).add(name)
    rows = []
    for code in sorted(source):
        if min_code is not None and code < min_code:
            continue
        name = source[code]
        if prefix and not name.startswith(prefix):
            continue
        rows.append(derive(code, name, len(counts.get(code, {name}))))
    return rows


def error_names():
    return [errno.errorcode[c] for c in sorted(errno.errorcode)]


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["code"], r["name"], _bool_cell(r["is_alias"]), _bool_cell(r["is_nonblocking_alias"]), r["alias_count"]])
    return buf.getvalue()


def render_json(rows):
    return json.dumps({"count": len(rows), "errors": rows}, sort_keys=True, indent=2) + "\n"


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
            prefix = value
        elif matched == "--min-code":
            try:
                min_code = int(value, 10)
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
