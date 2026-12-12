#!/usr/bin/env python3
"""List zoneinfo timezones as deterministic CSV/JSON rows.

Stdlib-only, offline. Default data comes from
zoneinfo.available_timezones(), sorted by zone name.

Columns derivable from the zone name alone, no network:
  zone       zone name, e.g. Europe/London
  region     prefix before the first '/', e.g. Europe;
             empty string for single-component zones (UTC)
  components number of '/'-separated parts, e.g. 2 for
             Europe/London, 3 for America/Argentina/Buenos_Aires
  is_utc     true for UTC/GMT/UCT-style zones: UTC, GMT, UCT,
             Etc/UTC, Etc/GMT, Etc/UCT, Etc/GMT+0, Etc/GMT-0
             (compared case-insensitively)

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import io
import json
import sys
import zoneinfo

USAGE = "usage: zoneinfo_rows.py [--format csv|json] [--prefix PREFIX] [--region REGION] [--output PATH]"
COLUMNS = ["zone", "region", "components", "is_utc"]
UTC_ZONES = {
    "utc", "gmt", "uct",
    "etc/utc", "etc/gmt", "etc/uct", "etc/gmt+0", "etc/gmt-0",
}


def derive(zone):
    parts = zone.split("/")
    region = parts[0] if len(parts) > 1 else ""
    return {
        "zone": zone,
        "region": region,
        "components": len(parts),
        "is_utc": zone.lower() in UTC_ZONES,
    }


def build_rows(zones=None, prefix=None, region=None):
    source = zoneinfo.available_timezones() if zones is None else zones
    rows = [derive(z) for z in sorted(source)]
    if prefix:
        rows = [r for r in rows if r["zone"].startswith(prefix)]
    if region is not None:
        rows = [r for r in rows if r["region"] == region]
    return rows


def zone_names():
    return sorted(zoneinfo.available_timezones())


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["zone"], r["region"], r["components"], _bool_cell(r["is_utc"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "zones": rows}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    region = None
    output = None
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in ("--format", "--prefix", "--region", "--output"):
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
        elif matched == "--region":
            region = value
        else:
            output = value
    return fmt, prefix, region, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, region, output = parsed
    rows = build_rows(prefix=prefix, region=region)
    text = render(rows, fmt)
    try:
        if output:
            with open(output, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        else:
            try:
                sys.stdout.reconfigure(encoding="utf-8")
            except Exception:
                pass
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
