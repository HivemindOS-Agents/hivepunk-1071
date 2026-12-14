#!/usr/bin/env python3
"""Fixture self-tests for tz_offsets.py. No network. Exits 0 only if all pass."""
import csv
import io
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from zoneinfo import available_timezones

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tz_offsets  # noqa: E402

CHECKS = []
WINTER = "2024-01-15"
SUMMER = "2024-07-15"
# Known offsets (zone -> (utc_offset, offset_seconds)) at fixed instants.
WINTER_EXPECTED = {
    "UTC": ("+00:00", "0"),
    "Europe/London": ("+00:00", "0"),
    "America/New_York": ("-05:00", "-18000"),
    "America/Chicago": ("-06:00", "-21600"),
    "Asia/Kathmandu": ("+05:45", "20700"),
    "Australia/Sydney": ("+11:00", "39600"),
}
SUMMER_EXPECTED = {
    "UTC": ("+00:00", "0"),
    "Europe/London": ("+01:00", "3600"),
    "America/New_York": ("-04:00", "-14400"),
    "America/Chicago": ("-05:00", "-18000"),
    "Asia/Kathmandu": ("+05:45", "20700"),
    "Australia/Sydney": ("+10:00", "36000"),
}
_OFFSET_RE = re.compile(r"^[+-]\d{2}:\d{2}(:\d{2})?$")


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print("%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- " + str(detail)) if detail and not cond else ""))
    return bool(cond)


def cli(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "tz_offsets.py"), *args], capture_output=True, text=True, cwd=HERE)


def rows_by_zone(rows):
    return {r["zone"]: r for r in rows}


def main():
    # --- Import / API on the live set ---
    zones = tz_offsets.get_zones()
    check("import: get_zones returns list", isinstance(zones, list))
    check("live count > 0", len(zones) > 0, len(zones))
    check("live zones sorted", zones == sorted(zones))
    check("live zones match independent sorted(available_timezones())", zones == sorted(available_timezones()))
    check("live zones unique", len(zones) == len(set(zones)))

    winter_at = tz_offsets.parse_at(WINTER)
    check("api parse_at date-only is midnight UTC", winter_at == datetime(2024, 1, 15, tzinfo=timezone.utc), winter_at)
    check("api parse_at Z", tz_offsets.parse_at("2024-07-15T12:00:00Z") == datetime(2024, 7, 15, 12, 0, tzinfo=timezone.utc))
    check("api parse_at naive assumed UTC", tz_offsets.parse_at("2024-07-15T12:00:00") == datetime(2024, 7, 15, 12, 0, tzinfo=timezone.utc))
    check("api parse_at aware offset kept", tz_offsets.parse_at("2024-07-15T12:00:00+02:00").utcoffset().total_seconds() == 7200)
    check("api parse_at None is today UTC midnight", tz_offsets.parse_at(None).tzinfo is not None and (tz_offsets.parse_at(None).hour, tz_offsets.parse_at(None).minute, tz_offsets.parse_at(None).second) == (0, 0, 0))

    wrows = tz_offsets.build_rows(winter_at)
    check("rows count matches zones", len(wrows) == len(zones))
    check("rows sorted by zone", [r["zone"] for r in wrows] == zones)
    check("row fields exactly FIELDS in order", all(list(r.keys()) == tz_offsets.FIELDS for r in wrows))
    check("row region derivation", all(r["region"] == (r["zone"].split("/", 1)[0] if "/" in r["zone"] else "") for r in wrows))
    check("every loaded offset matches iso-ish shape", all(r["utc_offset"] == "" or _OFFSET_RE.match(r["utc_offset"]) for r in wrows))
    check("offset_seconds agrees with utc_offset (loaded rows)", all(r["offset_seconds"] == "" or tz_offsets.format_offset(__import__("datetime").timedelta(seconds=int(r["offset_seconds"]))) == r["utc_offset"] for r in wrows))
    wz = rows_by_zone(wrows)
    for zone, (off, secs) in WINTER_EXPECTED.items():
        r = wz.get(zone)
        check("winter offset %s == %s/%s" % (zone, off, secs), r is not None and r["utc_offset"] == off and r["offset_seconds"] == secs, r)
    srows = tz_offsets.build_rows(tz_offsets.parse_at(SUMMER))
    sz = rows_by_zone(srows)
    for zone, (off, secs) in SUMMER_EXPECTED.items():
        r = sz.get(zone)
        check("summer offset %s == %s/%s" % (zone, off, secs), r is not None and r["utc_offset"] == off and r["offset_seconds"] == secs, r)
    check("DST changes London winter->summer", wz["Europe/London"]["utc_offset"] != sz["Europe/London"]["utc_offset"])
    check("deterministic rebuild (winter)", tz_offsets.build_rows(winter_at) == wrows)
    check("deterministic CSV bytes", tz_offsets.rows_to_csv(wrows) == tz_offsets.rows_to_csv(tz_offsets.build_rows(winter_at)))
    check("format_offset zero", tz_offsets.format_offset(__import__("datetime").timedelta(0)) == "+00:00")
    check("format_offset negative with seconds", tz_offsets.format_offset(__import__("datetime").timedelta(seconds=-3661)) == "-01:01:01")
    check("unknown zone yields empty offset, no crash", tz_offsets.offset_for_zone("No/Such_Zone", winter_at) == ("", ""))

    # --- API: region filter ---
    eur = tz_offsets.filter_by_region_prefix(wrows, "Europe")
    check("api region Europe all Europe/", [r["zone"] for r in eur] == [z for z in zones if z.startswith("Europe/")])
    check("api region prefix Eur", tz_offsets.filter_by_region_prefix(wrows, "Eur") == eur)
    check("api region case-sensitive", tz_offsets.filter_by_region_prefix(wrows, "europe") == [])
    check("api region no-match empty", tz_offsets.filter_by_region_prefix(wrows, "Nowhere") == [])
    check("api region does not mutate input", len(wrows) == len(zones))
    for label, bad in [("empty", ""), ("whitespace", "  "), ("inner space", "Eur ope"), ("slash", "/Europe"), ("dot", "Europe.")]:
        try:
            tz_offsets.filter_by_region_prefix(wrows, bad)
            check("api region rejects %s" % label, False, bad)
        except ValueError:
            check("api region rejects %s" % label, True)

    # --- API: group-by offset ---
    groups = tz_offsets.group_by_offset(wrows)
    counts = Counter((r["utc_offset"], r["offset_seconds"]) for r in wrows)
    expected_groups = [{"utc_offset": o, "offset_seconds": s, "count": counts[(o, s)]} for (o, s) in sorted(counts, key=tz_offsets._group_sort_key)]
    check("api group-by matches Counter (sorted)", groups == expected_groups, groups[:3])
    check("api group-by sums to total", sum(g["count"] for g in groups) == len(wrows))
    secs_seq = [int(g["offset_seconds"]) for g in groups if g["offset_seconds"] != ""]
    check("api group-by numeric ascending", secs_seq == sorted(secs_seq), secs_seq[:5])
    check("api group-by deterministic", tz_offsets.group_by_offset(wrows) == groups)
    check("api group-by empty rows", tz_offsets.group_by_offset([]) == [])
    check("api group-by fixture rows", tz_offsets.group_by_offset([wz["UTC"], wz["Europe/London"], wz["America/New_York"]]) == [{"utc_offset": "-05:00", "offset_seconds": "-18000", "count": 1}, {"utc_offset": "+00:00", "offset_seconds": "0", "count": 2}])
    check("api grouped csv header", tz_offsets.grouped_to_csv(groups).splitlines()[0] == "utc_offset,offset_seconds,count")
    check("api grouped csv empty header-only", tz_offsets.grouped_to_csv([]) == "utc_offset,offset_seconds,count\n")
    gobj = tz_offsets.grouped_to_json_obj(groups, winter_at)
    check("api grouped json obj", gobj["total"] == len(wrows) and gobj["group_count"] == len(groups) and gobj["groups"] == groups and gobj["at"] == winter_at.isoformat())

    # --- CLI text / --json ---
    p = cli("--at", WINTER)
    check("cli text exit 0", p.returncode == 0, (p.returncode, p.stderr[:200]))
    check("cli text header", p.stdout.splitlines()[0] == "zone,region,utc_offset,offset_seconds" if p.stdout else False, p.stdout[:80])
    parsed = list(csv.DictReader(io.StringIO(p.stdout))) if p.stdout else []
    check("cli text rows match API", [r["zone"] for r in parsed] == zones and len(parsed) == len(zones))
    check("cli text UTC winter offset", parsed and rows_by_zone(parsed)["UTC"]["utc_offset"] == "+00:00")
    pj = cli("--at", WINTER, "--json")
    jok = False
    if pj.returncode == 0:
        o = json.loads(pj.stdout)
        jok = o.get("count") == len(zones) and [r["zone"] for r in o["zones"]] == zones and o.get("at", "").startswith("2024-01-15") and all(list(r.keys()) == tz_offsets.FIELDS for r in o["zones"])
    check("cli --json agrees with text/API", jok, (pj.returncode, pj.stderr[:200]))
    check("cli determinism", cli("--at", WINTER).stdout == p.stdout and cli("--at", WINTER, "--json").stdout == pj.stdout)
    pd = cli("--json")
    dok = False
    if pd.returncode == 0:
        o = json.loads(pd.stdout)
        dok = o.get("count") == len(zones) and "T00:00:00+00:00" in o.get("at", "")
    check("cli default --at is today UTC midnight (shape)", dok, (pd.returncode, pd.stdout[:120]))
    ps = cli("--at", SUMMER, "--json")
    sok = False
    if ps.returncode == 0:
        sok = rows_by_zone(json.loads(ps.stdout)["zones"]).get("Europe/London", {}).get("utc_offset") == "+01:00"
    check("cli summer London +01:00", sok, (ps.returncode, ps.stderr[:200]))
    pz = cli("--at", "2024-07-15T12:00:00Z", "--json")
    zok = False
    if pz.returncode == 0:
        o = json.loads(pz.stdout)
        zok = rows_by_zone(o["zones"])["America/New_York"]["utc_offset"] == "-04:00" and o["at"] == "2024-07-15T12:00:00+00:00"
    check("cli --at with Z", zok, (pz.returncode, pz.stdout[:120]))

    # --- CLI --region ---
    pr = cli("--at", WINTER, "--json", "--region", "Europe")
    rok = False
    if pr.returncode == 0:
        o = json.loads(pr.stdout)
        rok = [r["zone"] for r in o["zones"]] == [z for z in zones if z.startswith("Europe/")] and o["count"] > 0
    check("cli --region Europe", rok, (pr.returncode, pr.stderr[:200]))
    pn = cli("--at", WINTER, "--json", "--region", "Nowhere")
    nok = pn.returncode == 0 and json.loads(pn.stdout)["count"] == 0 and json.loads(pn.stdout)["zones"] == []
    check("cli --region no-match JSON empty success", nok, (pn.returncode, pn.stdout[:120]))
    pnc = cli("--at", WINTER, "--region", "Nowhere")
    check("cli --region no-match CSV header-only", pnc.returncode == 0 and pnc.stdout == "zone,region,utc_offset,offset_seconds\n", (pnc.returncode, pnc.stdout[:120]))
    for label, bad in [("empty", ""), ("inner space", "Eur ope"), ("slash", "Europe/London")]:
        pb = cli("--region", bad)
        check("cli --region rejects %s exit2 no-stdout" % label, pb.returncode == 2 and pb.stdout == "", (pb.returncode, pb.stdout[:80]))

    # --- CLI --group-by offset ---
    pg = cli("--at", WINTER, "--group-by", "offset")
    check("cli --group-by exit 0", pg.returncode == 0, (pg.returncode, pg.stderr[:200]))
    check("cli --group-by header", pg.stdout.splitlines()[0] == "utc_offset,offset_seconds,count" if pg.stdout else False)
    gparsed = list(csv.DictReader(io.StringIO(pg.stdout))) if pg.stdout else []
    check("cli --group-by matches API", gparsed == [{k: str(g[k]) for k in tz_offsets.GROUP_FIELDS} for g in groups], gparsed[:2])
    check("cli --group-by sums to total", sum(int(r["count"]) for r in gparsed) == len(zones))
    pgj = cli("--at", WINTER, "--group-by", "offset", "--json")
    gjok = False
    if pgj.returncode == 0:
        o = json.loads(pgj.stdout)
        gjok = o.get("total") == len(zones) and o.get("groups") == groups and o.get("at", "").startswith("2024-01-15")
    check("cli --group-by json agrees", gjok, (pgj.returncode, pgj.stdout[:160]))
    pgr = cli("--at", SUMMER, "--region", "Europe", "--group-by", "offset", "--json")
    grok = False
    if pgr.returncode == 0:
        o = json.loads(pgr.stdout)
        erows = tz_offsets.filter_by_region_prefix(srows, "Europe")
        grok = o.get("groups") == tz_offsets.group_by_offset(erows) and o.get("total") == len(erows)
    check("cli --group-by + region + summer combo", grok, (pgr.returncode, pgr.stderr[:200]))
    pge = cli("--at", WINTER, "--region", "Nowhere", "--group-by", "offset", "--json")
    check("cli --group-by empty json success", pge.returncode == 0 and json.loads(pge.stdout)["total"] == 0 and json.loads(pge.stdout)["groups"] == [], (pge.returncode, pge.stdout[:120]))
    check("cli --group-by bad value exit 2", cli("--group-by", "region").returncode == 2)
    check("cli --group-by deterministic", cli("--at", WINTER, "--group-by", "offset").stdout == pg.stdout)

    # --- Bad --at: API raises, CLI exits 2 with no stdout ---
    for label, bad in [("empty", ""), ("whitespace", "   "), ("garbage", "not-a-date"), ("bad month/day", "2024-13-40"), ("bad time", "2024-01-15T25:00:00"), ("slash date", "15/01/2024")]:
        try:
            tz_offsets.parse_at(bad)
            check("api parse_at rejects %s" % label, False, bad)
        except ValueError:
            check("api parse_at rejects %s" % label, True)
        pb = cli("--at", bad)
        check("cli --at %s exit2 no-stdout" % label, pb.returncode == 2 and pb.stdout == "", (pb.returncode, pb.stdout[:80], pb.stderr[:120]))
        pbj = cli("--at", bad, "--json", "--group-by", "offset")
        check("cli --at %s (+json/group) exit2 no-stdout" % label, pbj.returncode == 2 and pbj.stdout == "")
    check("cli unknown flag exit 2", cli("--no-such-flag").returncode == 2)

    failed = [n for n, ok in CHECKS if not ok]
    if failed:
        print("self-test: %d of %d checks failed: %s" % (len(failed), len(CHECKS), ", ".join(failed)))
        return 1
    print("self-test: all checks passed (%d checks)" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
