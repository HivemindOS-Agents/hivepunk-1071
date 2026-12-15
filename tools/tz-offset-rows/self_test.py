#!/usr/bin/env python3
"""Self-test for tz_offsets.py: stdlib only, no network, CLI subprocess checks."""
import csv, io, json, subprocess, sys
from pathlib import Path
from zoneinfo import available_timezones

HERE = Path(__file__).resolve().parent
TOOL = HERE / "tz_offsets.py"

def run(*args):
    p = subprocess.run([sys.executable, str(TOOL), *args], cwd=str(HERE),
                       capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr

def ok(*args):
    c, out, err = run(*args)
    assert c == 0, (args, c, err)
    return out

def csv_rows(out):
    return list(csv.DictReader(io.StringIO(out)))

def jrows(out):
    return json.loads(out)

def by_zone(rows, zone):
    m = [r for r in rows if r["zone"] == zone]
    assert len(m) == 1, (zone, m)
    return m[0]

def main():
    # Sorted CSV (winter) + header/fields + full zone set
    out = ok("--at", "2024-01-15")
    assert out.splitlines()[0] == "zone,region,utc_offset,offset_seconds"
    rows = csv_rows(out)
    zones = [r["zone"] for r in rows]
    assert zones == sorted(zones), "CSV not sorted"
    assert zones == sorted(available_timezones()), "zone set mismatch"
    assert len(zones) > 100, len(zones)
    assert all(list(r) == ["zone", "region", "utc_offset", "offset_seconds"] for r in rows[:3])

    # JSON agreement with CSV
    j = jrows(ok("--at", "2024-01-15", "--json"))
    assert j["count"] == len(rows) and j["zones"] == rows, "JSON/CSV mismatch"
    assert j["at"].startswith("2024-01-15"), j["at"]

    # DST: Europe/London and America/New_York, winter vs summer
    cases = [
        ("Europe", "Europe/London", "2024-01-15", "+00:00", "0"),
        ("Europe", "Europe/London", "2024-07-15", "+01:00", "3600"),
        ("America", "America/New_York", "2024-01-15", "-05:00", "-18000"),
        ("America", "America/New_York", "2024-07-15", "-04:00", "-14400"),
    ]
    for region, zone, date, off, secs in cases:
        r = by_zone(csv_rows(ok("--at", date, "--region", region)), zone)
        assert r["utc_offset"] == off and r["offset_seconds"] == secs, (zone, date, r)
        rj = by_zone(jrows(ok("--at", date, "--region", region, "--json"))["zones"], zone)
        assert rj == r, (rj, r)

    # --region filtering
    erows = csv_rows(ok("--at", "2024-01-15", "--region", "Europe"))
    assert erows and all(r["region"] == "Europe" for r in erows), erows[:3]
    assert by_zone(erows, "Europe/London")["utc_offset"] == "+00:00"
    arows = csv_rows(ok("--at", "2024-07-15", "--region", "America"))
    assert arows and all(r["region"].startswith("America") for r in arows)
    # Well-formed prefix matching nothing: success, header only
    assert ok("--at", "2024-01-15", "--region", "Nowhere") == "zone,region,utc_offset,offset_seconds\n"
    assert jrows(ok("--at", "2024-01-15", "--region", "Nowhere", "--json"))["count"] == 0

    # --group-by offset: CSV/JSON agree, sorted numerically, totals match
    gout = ok("--at", "2024-01-15", "--group-by", "offset")
    assert gout.splitlines()[0] == "utc_offset,offset_seconds,count"
    groups = csv_rows(gout)
    gj = jrows(ok("--at", "2024-01-15", "--group-by", "offset", "--json"))
    assert gj["total"] == len(rows) and gj["group_count"] == len(groups)
    assert sum(int(g["count"]) for g in groups) == len(rows)
    secs = [int(g["offset_seconds"]) for g in groups if g["offset_seconds"] != ""]
    assert secs == sorted(secs), "groups not sorted by offset_seconds"
    norm = [{"utc_offset": g["utc_offset"], "offset_seconds": g["offset_seconds"], "count": int(g["count"])} for g in groups]
    assert gj["groups"] == norm, "group JSON/CSV mismatch"
    assert any(g["utc_offset"] == "+00:00" and g["offset_seconds"] == "0" for g in groups)
    # Group-by respects --region
    ej = jrows(ok("--at", "2024-01-15", "--region", "Europe", "--group-by", "offset", "--json"))
    assert ej["total"] == len(erows), (ej["total"], len(erows))

    # --compare-at: delta, inclusions/exclusions, sorted, determinism
    cargs = ("--at", "2024-01-15", "--compare-at", "2024-07-15")
    cout1 = ok(*cargs); cout2 = ok(*cargs)
    assert cout1 == cout2, "compare-at not deterministic"
    assert cout1.splitlines()[0] == ("zone,region,offset_at,offset_seconds_at," "offset_compare_at,offset_seconds_compare_at,delta_seconds")
    crows = csv_rows(cout1)
    czones = [r["zone"] for r in crows]
    assert czones == sorted(czones), "compare rows not sorted"
    cj = jrows(ok(*cargs, "--json"))
    assert cj["count"] == len(crows) and cj["zones"] == crows, "compare JSON/CSV mismatch"
    for zone, delta in [("Europe/London", "3600"), ("America/New_York", "3600"), ("Australia/Sydney", "-3600")]:
        r = by_zone(crows, zone)
        assert r["delta_seconds"] == delta, (zone, r)
        assert int(r["offset_seconds_compare_at"]) - int(r["offset_seconds_at"]) == int(delta)
    assert "UTC" not in czones and "Asia/Kathmandu" not in czones, czones
    # Compare respects --region; comparing a date to itself is empty
    crj = jrows(ok(*cargs, "--region", "Europe", "--json"))
    assert all(r["region"] == "Europe" for r in crj["zones"]) and crj["count"] > 0
    assert jrows(ok("--at", "2024-01-15", "--compare-at", "2024-01-15", "--json"))["count"] == 0

    # Bad date / bad region / bad combination: exit 2, nothing on stdout
    bad = [
        ("--at", "2024-13-40"), ("--at", "not-a-date"), ("--at", "2024-01-15", "--compare-at", "bogus"),
        ("--at", "2024-01-15", "--region", "Bad Region"), ("--at", "2024-01-15", "--region", "../bad"),
        ("--at", "2024-01-15", "--region", ""),
        ("--at", "2024-01-15", "--compare-at", "2024-07-15", "--group-by", "offset"),
    ]
    for args in bad:
        c, out2, err = run(*args)
        assert c == 2 and out2 == "" and err.strip(), (args, c, out2, err)
    print("PASS")

if __name__ == "__main__":
    main()
