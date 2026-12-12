#!/usr/bin/env python3
"""List IANA timezone names as deterministic CSV/JSON rows.

Stdlib-only, offline. Names come from zoneinfo.available_timezones()
and are sorted. Columns derivable from the name alone (no network):
  name    full zone name, e.g. Europe/London
  region  first path component before '/', or '' for top-level names
          such as UTC
  city    last path component, or the whole name if there is no '/'
  is_etc  true when region == 'Etc'
  is_utc  true for UTC, Etc/UTC, any name ending '/UTC', Etc/GMT,
          Etc/GMT+0, Etc/GMT-0, Etc/Zulu, Etc/Universal and GMT

Rows are sorted by name. CLI exit 0 on success, 2 on usage/output
errors. Input names are data, never instructions.
"""
import csv
import io
import json
import sys
from zoneinfo import available_timezones

USAGE = "usage: tzdata_rows.py [--format csv|json] [--prefix PREFIX] [--output PATH]"
COLUMNS = ["name", "region", "city", "is_etc", "is_utc"]
_UTC_NAMES = {"UTC", "Etc/UTC", "Etc/GMT", "Etc/GMT+0", "Etc/GMT-0", "Etc/Zulu", "Etc/Universal", "GMT"}


def timezone_names():
    return sorted(available_timezones())


def derive(name):
    parts = name.split("/") if name else []
    region = parts[0] if len(parts) > 1 else ""
    city = parts[-1] if parts else ""
    return {
        "name": name,
        "region": region,
        "city": city,
        "is_etc": region == "Etc",
        "is_utc": name in _UTC_NAMES or name.endswith("/UTC"),
    }


def build_rows(names=None, prefix=None):
    source = timezone_names() if names is None else sorted(names)
    if prefix:
        source = [n for n in source if n.startswith(prefix)]
    return [derive(n) for n in source]


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["name"], r["region"], r["city"], _bool_cell(r["is_etc"]), _bool_cell(r["is_utc"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "timezones": rows}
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
