#!/usr/bin/env python3
"""One sorted CSV/JSON row per IANA zone: UTC offset at a date.

Stdlib only (zoneinfo, argparse, csv, json). Options:
  --at YYYY-MM-DD        date to evaluate (default: today, midnight UTC)
  --compare-at YYYY-MM-DD  only zones whose offset changes vs --at,
                         with delta_seconds = compare - at
  --region PREFIX        zone-name prefix filter (e.g. Europe)
  --group-by offset      count zones per utc_offset (conflicts with --compare-at)
  --json                 JSON instead of CSV
Exit 0 ok, 2 bad date/region/usage (nothing on stdout).

All offset/delta values are decimal strings in BOTH CSV and JSON, so
CSV and JSON rows are identical dicts and int(delta) arithmetic works.
"""
import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

FIELDS = ["zone", "region", "utc_offset", "offset_seconds"]
COMPARE_FIELDS = ["zone", "region", "offset_at", "offset_seconds_at",
                  "offset_compare_at", "offset_seconds_compare_at", "delta_seconds"]
GROUP_FIELDS = ["utc_offset", "offset_seconds", "count"]
REGION_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_+\-/]*$")


class BadInput(ValueError):
    pass


def parse_date(text, label="--at"):
    if text is None:
        now = datetime.now(timezone.utc)
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or ""):
        raise BadInput("bad date for %s: %r (want YYYY-MM-DD)" % (label, text))
    try:
        return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise BadInput("bad date for %s: %r (%s)" % (label, text, exc))


def validate_region(region):
    if region is None:
        return ""
    if not region or ".." in region or not REGION_RE.fullmatch(region):
        raise BadInput("bad region: %r" % (region,))
    return region


def fmt_offset(seconds):
    sign = "-" if seconds < 0 else "+"
    a = abs(int(seconds))
    h, rem = divmod(a, 3600)
    m, s = divmod(rem, 60)
    if s:
        return "%s%02d:%02d:%02d" % (sign, h, m, s)
    return "%s%02d:%02d" % (sign, h, m)


def region_of(zone):
    return zone.split("/")[0] if "/" in zone else "UTC"


def offset_seconds(zone, at_dt):
    local = at_dt.astimezone(ZoneInfo(zone))
    off = local.utcoffset()
    if off is None:
        raise BadInput("no offset for zone %s" % zone)
    return int(off.total_seconds())


def get_zones(region=""):
    zones = sorted(available_timezones())
    if region:
        zones = [z for z in zones if z.startswith(region)]
    return zones


def build_rows(at_dt, region="", compare_dt=None):
    rows = []
    for zone in get_zones(region):
        try:
            secs = offset_seconds(zone, at_dt)
        except Exception:
            continue
        if compare_dt is None:
            rows.append({"zone": zone, "region": region_of(zone),
                         "utc_offset": fmt_offset(secs),
                         "offset_seconds": str(secs)})
        else:
            try:
                cse = offset_seconds(zone, compare_dt)
            except Exception:
                continue
            if cse == secs:
                continue
            rows.append({"zone": zone, "region": region_of(zone),
                         "offset_at": fmt_offset(secs),
                         "offset_seconds_at": str(secs),
                         "offset_compare_at": fmt_offset(cse),
                         "offset_seconds_compare_at": str(cse),
                         "delta_seconds": str(cse - secs)})
    return rows


def group_rows(rows):
    counts = {}
    for r in rows:
        key = (r["utc_offset"], r["offset_seconds"])
        counts[key] = counts.get(key, 0) + 1
    groups = [{"utc_offset": k[0], "offset_seconds": k[1], "count": str(v)}
              for k, v in counts.items()]
    groups.sort(key=lambda g: int(g["offset_seconds"]))
    return groups


def to_csv(rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in fields})
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="UTC offset rows per IANA zone, sorted by zone.")
    p.add_argument("--at", default=None, metavar="YYYY-MM-DD")
    p.add_argument("--compare-at", default=None, metavar="YYYY-MM-DD")
    p.add_argument("--region", default=None, metavar="PREFIX")
    p.add_argument("--group-by", default=None, metavar="offset")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        if args.group_by is not None and args.group_by != "offset":
            raise BadInput("only --group-by offset is supported: %r" % args.group_by)
        if args.group_by and args.compare_at:
            raise BadInput("--group-by and --compare-at conflict")
        region = validate_region(args.region)
        at_dt = parse_date(args.at, "--at")
        compare_dt = parse_date(args.compare_at, "--compare-at") if args.compare_at else None
    except BadInput as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 2
    rows = build_rows(at_dt, region, compare_dt)
    if args.group_by:
        groups = group_rows(rows)
        if args.json:
            obj = {"at": at_dt.date().isoformat(), "total": len(rows),
                   "group_count": len(groups),
                   "groups": [{"utc_offset": g["utc_offset"],
                                "offset_seconds": g["offset_seconds"],
                                "count": int(g["count"])} for g in groups]}
            sys.stdout.write(json.dumps(obj, indent=2) + "\n")
        else:
            sys.stdout.write(to_csv(groups, GROUP_FIELDS))
        return 0
    if args.json:
        obj = {"at": at_dt.date().isoformat(), "count": len(rows), "zones": rows}
        if compare_dt is not None:
            obj["compare_at"] = compare_dt.date().isoformat()
        sys.stdout.write(json.dumps(obj, indent=2) + "\n")
    else:
        fields = COMPARE_FIELDS if compare_dt is not None else FIELDS
        sys.stdout.write(to_csv(rows, fields))
    return 0


if __name__ == "__main__":
    sys.exit(main())
