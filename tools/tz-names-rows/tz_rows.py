#!/usr/bin/env python3
"""Deterministic rows of IANA timezone names from stdlib zoneinfo.

Source of truth is zoneinfo.available_timezones() from the running
interpreter only -- no network, no system tzdata files beyond what
zoneinfo itself already loads, no third-party packages.

Rows are sorted alphabetically by zone name (plain str sort, so the
output is byte-for-byte reproducible on a given interpreter/tzdata).
Each row has: zone, key (same value; zoneinfo exposes keys, not a
separate canonical name), region (text before the first '/', or ''),
aliases (always '' -- zoneinfo.available_timezones() does not expose
link/alias relationships, so none are invented), and note (a short
provenance string). Stdlib only.

Modes:
  default            CSV (or --json) rows for all zones.
  --region PREFIX    keep only rows whose region starts with PREFIX
                     (case-sensitive plain prefix; '' region never matches
                     a non-empty PREFIX). An empty/non-matching result is
                     still success: header-only CSV / count 0 JSON.
  --group-by region  emit per-region counts (columns region,count in CSV;
                     {total, group_count, groups:[{region,count}]} in JSON),
                     sorted by region with plain string sort ('' first).
                     May be combined with --region and --override.
  --out-dir DIR      writes the (possibly filtered/grouped) representation
                     as timezones.csv + timezones.json in DIR. Without
                     --group-by these are the existing row files; with it
                     they are the grouped files (same filenames).
"""
import argparse
import csv
import io
import json
import os
import re
import sys
from collections import Counter
from zoneinfo import available_timezones

FIELDS = ["zone", "key", "region", "aliases", "note"]
GROUP_FIELDS = ["region", "count"]
_ZONE_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_+\-/\.]*$")
_REGION_PREFIX_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_+\-]*$")


class BadInput(ValueError):
    pass


def parse_override(text):
    """Parse a comma-separated override into a sorted unique zone list.

    Raises BadInput (a ValueError) on empty input, empty entries
    (e.g. ',,' or a trailing comma), whitespace inside an entry,
    absolute paths, '..' components, or characters outside the
    conservative zone-name alphabet. Membership in the live
    available_timezones() set is NOT required, so fixture zones in
    tests work on any host.
    """
    if text is None:
        raise BadInput("empty override: no zones given")
    parts = text.split(",")
    zones = []
    for part in parts:
        entry = part.strip()
        if not entry:
            raise BadInput("empty override entry in %r" % (text,))
        if entry.startswith("/") or ".." in entry.split("/"):
            raise BadInput("bad zone name: %r" % (entry,))
        if not _ZONE_RE.match(entry):
            raise BadInput("bad zone name: %r" % (entry,))
        zones.append(entry)
    if not zones:
        raise BadInput("empty override: no zones given")
    return sorted(set(zones))


def validate_region_prefix(prefix):
    """Return prefix or raise BadInput. Empty/whitespace/bad chars rejected."""
    if prefix is None or prefix == "":
        raise BadInput("empty region prefix: no prefix given")
    if prefix != prefix.strip() or any(ch.isspace() for ch in prefix):
        raise BadInput("bad region prefix: %r" % (prefix,))
    if not _REGION_PREFIX_RE.match(prefix):
        raise BadInput("bad region prefix: %r" % (prefix,))
    return prefix


def get_zones(override=None):
    """Sorted zone names: live zoneinfo set, or a parsed override."""
    if override is not None:
        return parse_override(override)
    return sorted(available_timezones())


def make_row(zone):
    region = zone.split("/", 1)[0] if "/" in zone else ""
    return {
        "zone": zone,
        "key": zone,
        "region": region,
        "aliases": "",
        "note": "zoneinfo.available_timezones()",
    }


def build_rows(zones=None):
    if zones is None:
        zones = get_zones()
    return [make_row(z) for z in sorted(zones)]


def filter_by_region_prefix(rows, prefix):
    """Rows (order preserved) whose region starts with prefix. Raises BadInput on bad prefix."""
    prefix = validate_region_prefix(prefix)
    return [r for r in rows if r["region"].startswith(prefix)]

# Short alias for convenience.
filter_rows_by_region = filter_by_region_prefix


def group_by_region(rows):
    """Deterministic [{'region':..., 'count':...}] sorted by region ('' first)."""
    counts = Counter(r["region"] for r in rows)
    return [{"region": region, "count": counts[region]} for region in sorted(counts)]


def rows_to_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row[k] for k in FIELDS})
    return buf.getvalue()


def rows_to_json_obj(rows):
    return {"count": len(rows), "zones": [{k: r[k] for k in FIELDS} for r in rows]}


def rows_to_json(rows):
    return json.dumps(rows_to_json_obj(rows), indent=2, ensure_ascii=True) + "\n"


def grouped_to_csv(groups):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=GROUP_FIELDS, lineterminator="\n")
    writer.writeheader()
    for g in groups:
        writer.writerow({"region": g["region"], "count": g["count"]})
    return buf.getvalue()


def grouped_to_json_obj(groups):
    total = sum(g["count"] for g in groups)
    return {
        "total": total,
        "group_count": len(groups),
        "groups": [{"region": g["region"], "count": g["count"]} for g in groups],
    }


def grouped_to_json(groups):
    return json.dumps(grouped_to_json_obj(groups), indent=2, ensure_ascii=True) + "\n"


def write_out_dir(rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "timezones.csv")
    json_path = os.path.join(out_dir, "timezones.json")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(rows_to_csv(rows))
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(rows_to_json(rows))
    return csv_path, json_path


def write_grouped_out_dir(groups, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "timezones.csv")
    json_path = os.path.join(out_dir, "timezones.json")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(grouped_to_csv(groups))
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(grouped_to_json(groups))
    return csv_path, json_path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Deterministic CSV/JSON of zoneinfo.available_timezones() zones, sorted."
    )
    parser.add_argument("--json", action="store_true", help="emit JSON instead of CSV text")
    parser.add_argument("--out-dir", default=None, help="write timezones.csv and timezones.json into this directory")
    parser.add_argument("--override", default=None, metavar="ZONES", help="comma-separated zones instead of the live zoneinfo set (empty/bad input exits 2)")
    parser.add_argument("--region", default=None, metavar="PREFIX", help="keep only rows whose region starts with PREFIX (case-sensitive; empty/bad exits 2; no match is success with empty output)")
    parser.add_argument("--group-by", default=None, choices=["region"], dest="group_by", help="emit deterministic per-region counts sorted by region")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        rows = build_rows(get_zones(args.override))
        if args.region is not None:
            rows = filter_by_region_prefix(rows, args.region)
    except BadInput as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 2
    if args.group_by == "region":
        groups = group_by_region(rows)
        if args.out_dir:
            try:
                write_grouped_out_dir(groups, args.out_dir)
            except OSError as exc:
                print("error: %s" % (exc,), file=sys.stderr)
                return 2
            return 0
        if args.json:
            sys.stdout.write(grouped_to_json(groups))
        else:
            sys.stdout.write(grouped_to_csv(groups))
        return 0
    if args.out_dir:
        try:
            write_out_dir(rows, args.out_dir)
        except OSError as exc:
            print("error: %s" % (exc,), file=sys.stderr)
            return 2
        return 0
    if args.json:
        sys.stdout.write(rows_to_json(rows))
    else:
        sys.stdout.write(rows_to_csv(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
