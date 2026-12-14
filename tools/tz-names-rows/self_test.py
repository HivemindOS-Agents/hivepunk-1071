#!/usr/bin/env python3
"""Fixture self-tests for tz_rows.py. No network. Exits 0 only if all pass."""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
from zoneinfo import available_timezones

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tz_rows  # noqa: E402

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print("%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- " + str(detail)) if detail and not cond else ""))
    return bool(cond)


def cli(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "tz_rows.py"), *args], capture_output=True, text=True, cwd=HERE)


def main():
    # Import / API on the live set.
    zones = tz_rows.get_zones()
    check("import: get_zones returns list", isinstance(zones, list))
    check("live count > 0", len(zones) > 0, len(zones))
    check("live zones sorted", zones == sorted(zones))
    check("live zones match independent sorted(available_timezones())", zones == sorted(available_timezones()))
    check("live zones unique", len(zones) == len(set(zones)))
    rows = tz_rows.build_rows(zones)
    check("rows count matches zones", len(rows) == len(zones))
    check("rows sorted by zone", [r["zone"] for r in rows] == zones)
    check("row fields exactly FIELDS in order", all(list(r.keys()) == tz_rows.FIELDS for r in rows))
    check("row key == zone", all(r["key"] == r["zone"] for r in rows))
    check("row region derivation", all(r["region"] == (r["zone"].split("/", 1)[0] if "/" in r["zone"] else "") for r in rows))
    check("row aliases empty (not exposed by zoneinfo)", all(r["aliases"] == "" for r in rows))
    check("deterministic rebuild", tz_rows.build_rows(zones) == rows)
    check("deterministic CSV bytes", tz_rows.rows_to_csv(rows) == tz_rows.rows_to_csv(tz_rows.build_rows()))

    # Fixture override rows.
    fix = tz_rows.build_rows(tz_rows.get_zones("Europe/London,UTC,Europe/London,America/New_York"))
    check("override sorted+deduped", [r["zone"] for r in fix] == ["America/New_York", "Europe/London", "UTC"], fix)
    check("override region UTC empty", fix[2]["region"] == "")
    check("override region Europe", fix[1]["region"] == "Europe")

    # CLI text mode.
    p = cli()
    check("cli text exit 0", p.returncode == 0, (p.returncode, p.stderr[:200]))
    parsed = list(csv.DictReader(io.StringIO(p.stdout)))
    check("cli text header", p.stdout.splitlines()[0] == "zone,key,region,aliases,note" if p.stdout else False, p.stdout[:80])
    check("cli text rows match API (zone order)", [r["zone"] for r in parsed] == zones)
    check("cli text rows count > 0", len(parsed) > 0)

    # CLI --json agrees with text.
    pj = cli("--json")
    check("cli --json exit 0", pj.returncode == 0, (pj.returncode, pj.stderr[:200]))
    try:
        obj = json.loads(pj.stdout)
        jzones = [r["zone"] for r in obj["zones"]]
        check("cli --json count field", obj.get("count") == len(zones) == len(jzones))
        check("cli --json zones sorted and match text", jzones == zones)
        check("cli --json row keys order", all(list(r.keys()) == tz_rows.FIELDS for r in obj["zones"]))
    except Exception as exc:
        check("cli --json parses", False, exc)

    # CLI --out-dir writes matching files.
    with tempfile.TemporaryDirectory() as td:
        outd = os.path.join(td, "out")
        po = cli("--out-dir", outd)
        check("cli --out-dir exit 0", po.returncode == 0, (po.returncode, po.stderr[:200]))
        csv_path, json_path = os.path.join(outd, "timezones.csv"), os.path.join(outd, "timezones.json")
        check("out-dir csv exists", os.path.isfile(csv_path))
        check("out-dir json exists", os.path.isfile(json_path))
        if os.path.isfile(csv_path):
            check("out-dir csv matches stdout csv", open(csv_path, encoding="utf-8").read() == p.stdout)
        if os.path.isfile(json_path):
            check("out-dir json matches stdout json", open(json_path, encoding="utf-8").read() == pj.stdout)
        # Override via CLI.
        pf = cli("--json", "--override", "UTC,Europe/London")
        fok = False
        if pf.returncode == 0:
            fobj = json.loads(pf.stdout)
            fok = [r["zone"] for r in fobj["zones"]] == ["Europe/London", "UTC"] and fobj["count"] == 2
        check("cli --override fixture zones", fok, (pf.returncode, pf.stdout[:200], pf.stderr[:200]))

    # Empty / bad override: API raises, CLI exits 2 with no stdout rows.
    for label, bad in [("empty string", ""), ("whitespace only", "   "), ("empty entry", "UTC,,Europe/London"), ("trailing comma", "UTC,"), ("bad chars", "Bad Zone!"), ("absolute path", "/etc/passwd"), ("dot-dot", "../UTC")]:
        try:
            tz_rows.get_zones(bad)
            check("api rejects %s" % label, False, bad)
        except ValueError:
            check("api rejects %s" % label, True)
        pb = cli("--override", bad)
        check("cli exit 2 on %s" % label, pb.returncode == 2 and pb.stdout == "", (pb.returncode, pb.stdout[:80], pb.stderr[:120]))
    # argparse-level bad input also exits 2.
    check("cli unknown flag exit 2", cli("--no-such-flag").returncode == 2)

    failed = [n for n, ok in CHECKS if not ok]
    if failed:
        print("self-test: %d of %d checks failed: %s" % (len(failed), len(CHECKS), ", ".join(failed)))
        return 1
    print("self-test: all checks passed (%d checks)" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
