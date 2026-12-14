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
"""
import argparse
import csv
import io
import json
import os
import re
import sys
from zoneinfo import available_timezones

FIELDS = ["zone", "key", "region", "aliases", "note"]
_ZONE_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_+\-/\.]*$")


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


def write_out_dir(rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "timezones.csv")
    json_path = os.path.join(out_dir, "timezones.json")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(rows_to_csv(rows))
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(rows_to_json(rows))
    return csv_path, json_path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Deterministic CSV/JSON of zoneinfo.available_timezones() zones, sorted."
    )
    parser.add_argument("--json", action="store_true", help="emit JSON instead of CSV text")
    parser.add_argument("--out-dir", default=None, help="write timezones.csv and timezones.json into this directory")
    parser.add_argument("--override", default=None, metavar="ZONES", help="comma-separated zones instead of the live zoneinfo set (empty/bad input exits 2)")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        rows = build_rows(get_zones(args.override))
    except BadInput as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 2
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
