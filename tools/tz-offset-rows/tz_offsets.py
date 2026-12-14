#!/usr/bin/env python3
"""Deterministic rows of IANA timezone UTC offsets from stdlib zoneinfo.

Source of truth is zoneinfo.available_timezones() from the running
interpreter only -- no network, no third-party packages.

For each zone (sorted alphabetically, plain str sort), the UTC offset
is computed as ZoneInfo(zone).utcoffset() at one instant (--at), then
converted to the zone's local time. The offset is rendered with
timedelta.isoformat-style text via utcoffset().isoformat equivalent:
we format the timedelta as +HH:MM[:SS] (see format_offset()).

Modes:
  default             CSV (or --json) rows: zone,region,utc_offset,offset_seconds
  --at ISO            instant to evaluate offsets at. Accepts a date
                      (YYYY-MM-DD, taken as midnight UTC), a naive
                      datetime (taken as UTC), a datetime with offset,
                      or a trailing 'Z'. Default: today at midnight UTC
                      (datetime.now(timezone.utc).date()). Bad dates exit 2.
  --region PREFIX     keep only rows whose region (text before first '/')
                      starts with PREFIX (case-sensitive). No match is
                      success with empty output. Bad/empty prefix exits 2.
  --group-by offset   per-offset counts, sorted by offset_seconds then
                      utc_offset string (unknown/empty offset last).
                      CSV: utc_offset,offset_seconds,count
                      JSON: {at,total,group_count,groups:[...]}
                      May be combined with --region and --at.
"""
import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

FIELDS = ["zone", "region", "utc_offset", "offset_seconds"]
GROUP_FIELDS = ["utc_offset", "offset_seconds", "count"]
_REGION_PREFIX_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_+\-]*$")


class BadInput(ValueError):
    pass


def parse_at(text):
    """Parse --at into an aware datetime (an instant). Raises BadInput.

    Date-only -> midnight UTC. Naive datetime -> assumed UTC.
    Trailing 'Z' -> UTC. Aware datetimes kept as-is (converted per-zone
    later). Empty/whitespace/garbled input raises BadInput.
    """
    if text is None:
        return default_at()
    if not isinstance(text, str) or text.strip() == "":
        raise BadInput("bad --at date: %r" % (text,))
    s = text.strip()
    if s != text:
        raise BadInput("bad --at date: %r" % (text,))
    # Date-only fast path (also gives a clear error for bad dates).
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError as exc:
            raise BadInput("bad --at date: %r (%s)" % (text, exc))
    iso = s[:-1] + "+00:00" if s.endswith("Z") or s.endswith("z") else s
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError as exc:
        raise BadInput("bad --at date: %r (%s)" % (text, exc))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def default_at():
    return datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)


def validate_region_prefix(prefix):
    if prefix is None or prefix == "":
        raise BadInput("empty region prefix: no prefix given")
    if prefix != prefix.strip() or any(ch.isspace() for ch in prefix):
        raise BadInput("bad region prefix: %r" % (prefix,))
    if not _REGION_PREFIX_RE.match(prefix):
        raise BadInput("bad region prefix: %r" % (prefix,))
    return prefix


def format_offset(delta):
    """Format a timedelta offset as +HH:MM or +HH:MM:SS (isoformat style)."""
    if delta is None:
        return ""
    total = int(delta.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    h, rem = divmod(total, 3600)
    m, sec = divmod(rem, 60)
    if sec:
        return "%s%02d:%02d:%02d" % (sign, h, m, sec)
    return "%s%02d:%02d" % (sign, h, m)


def offset_for_zone(zone, at_dt):
    """(utc_offset_str, offset_seconds_str) for zone at instant at_dt.

    offset_seconds is '' if the zone cannot be loaded / has no offset.
    """
    try:
        tz = ZoneInfo(zone)
        delta = at_dt.astimezone(tz).utcoffset()
    except Exception:
        return "", ""
    if delta is None:
        return "", ""
    secs = int(delta.total_seconds())
    return format_offset(delta), str(secs)


def make_row(zone, at_dt):
    region = zone.split("/", 1)[0] if "/" in zone else ""
    off, secs = offset_for_zone(zone, at_dt)
    return {"zone": zone, "region": region, "utc_offset": off, "offset_seconds": secs}


def get_zones():
    return sorted(available_timezones())


def build_rows(at_dt=None, zones=None):
    if at_dt is None:
        at_dt = default_at()
    if zones is None:
        zones = get_zones()
    return [make_row(z, at_dt) for z in sorted(zones)]


def filter_by_region_prefix(rows, prefix):
    prefix = validate_region_prefix(prefix)
    return [r for r in rows if r["region"].startswith(prefix)]


def _group_sort_key(item):
    off, secs = item
    # Known offsets first, ordered numerically; empty offset last.
    return (1, 0, off) if secs == "" else (0, int(secs), off)


def group_by_offset(rows):
    counts = Counter((r["utc_offset"], r["offset_seconds"]) for r in rows)
    out = []
    for (off, secs) in sorted(counts, key=_group_sort_key):
        out.append({"utc_offset": off, "offset_seconds": secs, "count": counts[(off, secs)]})
    return out


def rows_to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in FIELDS})
    return buf.getvalue()


def rows_to_json_obj(rows, at_dt):
    return {"at": at_dt.isoformat(), "count": len(rows), "zones": [{k: r[k] for k in FIELDS} for r in rows]}


def rows_to_json(rows, at_dt):
    return json.dumps(rows_to_json_obj(rows, at_dt), indent=2, ensure_ascii=True) + "\n"


def grouped_to_csv(groups):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=GROUP_FIELDS, lineterminator="\n")
    w.writeheader()
    for g in groups:
        w.writerow({k: g[k] for k in GROUP_FIELDS})
    return buf.getvalue()


def grouped_to_json_obj(groups, at_dt):
    return {"at": at_dt.isoformat(), "total": sum(g["count"] for g in groups), "group_count": len(groups), "groups": [{k: g[k] for k in GROUP_FIELDS} for g in groups]}


def grouped_to_json(groups, at_dt):
    return json.dumps(grouped_to_json_obj(groups, at_dt), indent=2, ensure_ascii=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Deterministic CSV/JSON of zoneinfo zones with UTC offset at --at, sorted by zone.")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of CSV text")
    parser.add_argument("--at", default=None, metavar="ISO_DATE", help="date/datetime instant to evaluate offsets at (default: today UTC midnight); bad dates exit 2")
    parser.add_argument("--region", default=None, metavar="PREFIX", help="keep only rows whose region starts with PREFIX (case-sensitive; empty/bad exits 2)")
    parser.add_argument("--group-by", default=None, choices=["offset"], dest="group_by", help="emit deterministic per-offset counts sorted by offset")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        at_dt = parse_at(args.at)
        rows = build_rows(at_dt)
        if args.region is not None:
            rows = filter_by_region_prefix(rows, args.region)
    except BadInput as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 2
    if args.group_by == "offset":
        groups = group_by_offset(rows)
        sys.stdout.write(grouped_to_json(groups, at_dt) if args.json else grouped_to_csv(groups))
        return 0
    sys.stdout.write(rows_to_json(rows, at_dt) if args.json else rows_to_csv(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
