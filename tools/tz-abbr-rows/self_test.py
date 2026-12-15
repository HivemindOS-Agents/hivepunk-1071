#!/usr/bin/env python3
"""Folder-alone self-test for tz_abbr_rows.py: stdlib only, no network."""
import csv
import io
import subprocess
import sys
from pathlib import Path
from zoneinfo import available_timezones

HERE = Path(__file__).resolve().parent
TOOL = HERE / "tz_abbr_rows.py"


def run(*args):
    p = subprocess.run([sys.executable, str(TOOL), *args], cwd=str(HERE), capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def ok(*args):
    c, out, err = run(*args)
    assert c == 0, (args, c, err)
    return out


def rows(out):
    return list(csv.DictReader(io.StringIO(out)))


def by_zone(rs, zone):
    m = [r for r in rs if r["zone"] == zone]
    assert len(m) == 1, (zone, m)
    return m[0]


def main():
    # Winter fixtures: Europe/London GMT/0, America/New_York EST/-18000
    w = ok("--at", "2024-01-15")
    assert w.splitlines()[0] == "zone,abbreviation,offset_seconds", w.splitlines()[0]
    assert w == ok("--at", "2024-01-15"), "not deterministic"
    wr = rows(w)
    zones = [r["zone"] for r in wr]
    assert zones == sorted(zones), "not sorted by zone"
    assert zones == sorted(available_timezones()), "zone set mismatch"
    assert by_zone(wr, "Europe/London") == {"zone": "Europe/London", "abbreviation": "GMT", "offset_seconds": "0"}
    assert by_zone(wr, "America/New_York") == {"zone": "America/New_York", "abbreviation": "EST", "offset_seconds": "-18000"}
    assert all(list(r) == ["zone", "abbreviation", "offset_seconds"] for r in wr)
    # Summer fixtures: Europe/London BST/3600, America/New_York EDT/-14400
    sr = rows(ok("--at", "2024-07-15"))
    assert by_zone(sr, "Europe/London") == {"zone": "Europe/London", "abbreviation": "BST", "offset_seconds": "3600"}
    assert by_zone(sr, "America/New_York") == {"zone": "America/New_York", "abbreviation": "EDT", "offset_seconds": "-14400"}
    # --date alias agrees with --at
    assert ok("--date", "2024-01-15") == w
    # Bad dates: exit 2, nothing on stdout
    for bad in ("2024-13-40", "not-a-date", ""):
        c, out, err = run("--at", bad)
        assert c == 2 and out == "" and err.strip(), (bad, c, out, err)
    print("PASS")


if __name__ == "__main__":
    main()
