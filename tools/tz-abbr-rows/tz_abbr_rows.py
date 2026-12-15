#!/usr/bin/env python3
"""One CSV row per IANA zone: zone,abbreviation,offset_seconds.

Stdlib only (zoneinfo). Zones are sorted alphabetically.
Abbreviation is tzname() at the requested instant; offset_seconds
is int(utcoffset().total_seconds()). Exit 0 ok, 2 usage/bad date.
"""
import argparse
import csv
import io
import re
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

FIELDS = ["zone", "abbreviation", "offset_seconds"]


class BadInput(ValueError):
    pass


def parse_at(text):
    """Date YYYY-MM-DD -> midnight UTC; naive/aware ISO datetime also accepted."""
    if text is None:
        now = datetime.now(timezone.utc)
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    if not isinstance(text, str) or text.strip() == "" or text.strip() != text:
        raise BadInput("bad date: %r" % (text,))
    s = text.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError as exc:
            raise BadInput("bad date: %r (%s)" % (text, exc))
    iso = s[:-1] + "+00:00" if s.endswith(("Z", "z")) else s
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError as exc:
        raise BadInput("bad date: %r (%s)" % (text, exc))
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def row_for_zone(zone, at_dt):
    try:
        local = at_dt.astimezone(ZoneInfo(zone))
        off = local.utcoffset()
        abbr = local.tzname() or ""
    except Exception:
        return {"zone": zone, "abbreviation": "", "offset_seconds": ""}
    if off is None:
        return {"zone": zone, "abbreviation": abbr, "offset_seconds": ""}
    return {"zone": zone, "abbreviation": abbr, "offset_seconds": str(int(off.total_seconds()))}


def get_zones():
    return sorted(available_timezones())


def build_rows(at_dt=None, zones=None):
    if at_dt is None:
        at_dt = parse_at(None)
    if zones is None:
        zones = get_zones()
    return [row_for_zone(z, at_dt) for z in sorted(zones)]


def rows_to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in FIELDS})
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="CSV rows (zone,abbreviation,offset_seconds) per IANA zone, sorted by zone.")
    p.add_argument("--at", "--date", dest="at", default=None, metavar="YYYY-MM-DD", help="date to evaluate (default: today, midnight UTC)")
    args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        at_dt = parse_at(args.at)
    except BadInput as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 2
    sys.stdout.write(rows_to_csv(build_rows(at_dt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
