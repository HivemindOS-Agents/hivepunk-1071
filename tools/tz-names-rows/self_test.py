#!/usr/bin/env python3
"""Fixture self-tests for tz_rows.py. No network. Exits 0 only if all pass."""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from zoneinfo import available_timezones

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tz_rows  # noqa: E402

CHECKS = []
FIX = "Europe/London,UTC,Europe/London,America/New_York,America/Chicago,Europe/Paris,Etc/UTC"
FIX_ZONES = ["America/Chicago", "America/New_York", "Etc/UTC", "Europe/London", "Europe/Paris", "UTC"]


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
    fix_rows = tz_rows.build_rows(tz_rows.get_zones(FIX))
    check("fixture zones sorted+deduped", [r["zone"] for r in fix_rows] == FIX_ZONES, fix_rows)

    # API: --region filter.
    eur = tz_rows.filter_by_region_prefix(fix_rows, "Europe")
    check("api region Europe exact", [r["zone"] for r in eur] == ["Europe/London", "Europe/Paris"], eur)
    check("api region prefix Eur", [r["zone"] for r in tz_rows.filter_by_region_prefix(fix_rows, "Eur")] == ["Europe/London", "Europe/Paris"])
    check("api region prefix case-sensitive (europe empty)", tz_rows.filter_by_region_prefix(fix_rows, "europe") == [])
    check("api region America", [r["zone"] for r in tz_rows.filter_by_region_prefix(fix_rows, "America")] == ["America/Chicago", "America/New_York"])
    check("api region no-match empty list", tz_rows.filter_by_region_prefix(fix_rows, "Nowhere") == [])
    check("api region does not mutate input", len(fix_rows) == len(FIX_ZONES))
    for label, bad in [("empty", ""), ("whitespace", "  "), ("inner space", "Eur ope"), ("slash", "/Europe"), ("dot", "Europe.")]:
        try:
            tz_rows.filter_by_region_prefix(fix_rows, bad)
            check("api region rejects %s" % label, False, bad)
        except ValueError:
            check("api region rejects %s" % label, True)

    # API: --group-by region.
    groups = tz_rows.group_by_region(fix_rows)
    expected_groups = [{"region": "", "count": 1}, {"region": "America", "count": 2}, {"region": "Etc", "count": 1}, {"region": "Europe", "count": 2}]
    check("api group-by fixture counts sorted (empty first)", groups == expected_groups, groups)
    check("api group-by sums to row total", sum(g["count"] for g in groups) == len(fix_rows))
    check("api group-by deterministic", tz_rows.group_by_region(fix_rows) == groups)
    check("api group-by empty rows", tz_rows.group_by_region([]) == [])
    check("api grouped csv header+rows", tz_rows.grouped_to_csv(groups) == "region,count\n,1\nAmerica,2\nEtc,1\nEurope,2\n", repr(tz_rows.grouped_to_csv(groups)))
    check("api grouped csv empty header-only", tz_rows.grouped_to_csv([]) == "region,count\n")
    gobj = tz_rows.grouped_to_json_obj(groups)
    check("api grouped json obj", gobj == {"total": 6, "group_count": 4, "groups": expected_groups}, gobj)
    check("api grouped json empty", tz_rows.grouped_to_json_obj([]) == {"total": 0, "group_count": 0, "groups": []})
    check("api group-by live matches Counter", tz_rows.group_by_region(rows) == [{"region": r, "count": Counter(x["region"] for x in rows)[r]} for r in sorted(Counter(x["region"] for x in rows))])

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

    # CLI --region (fixture + live + empty result + bad prefix).
    pr = cli("--json", "--override", FIX, "--region", "Europe")
    rok = False
    if pr.returncode == 0:
        robj = json.loads(pr.stdout)
        rok = [r["zone"] for r in robj["zones"]] == ["Europe/London", "Europe/Paris"] and robj["count"] == 2
    check("cli --region fixture", rok, (pr.returncode, pr.stdout[:200], pr.stderr[:200]))
    pr2 = cli("--override", FIX, "--region", "Eur")
    check("cli --region text prefix", pr2.returncode == 0 and [r["zone"] for r in csv.DictReader(io.StringIO(pr2.stdout))] == ["Europe/London", "Europe/Paris"], (pr2.returncode, pr2.stdout[:200]))
    live_eur = [z for z in zones if z.startswith("Europe/")]
    ple = cli("--json", "--region", "Europe")
    lok = False
    if ple.returncode == 0:
        lok = [r["zone"] for r in json.loads(ple.stdout)["zones"]] == live_eur
    check("cli --region live Europe matches independent filter", lok, ple.stderr[:200])
    pn = cli("--json", "--override", FIX, "--region", "Nowhere")
    nok = False
    if pn.returncode == 0:
        o = json.loads(pn.stdout)
        nok = o == {"count": 0, "zones": []}
    check("cli --region no-match JSON empty success", nok, (pn.returncode, pn.stdout[:200], pn.stderr[:200]))
    pnc = cli("--override", FIX, "--region", "Nowhere")
    check("cli --region no-match CSV header-only success", pnc.returncode == 0 and pnc.stdout == "zone,key,region,aliases,note\n", (pnc.returncode, pnc.stdout[:120]))
    for label, bad in [("empty", ""), ("whitespace", " "), ("inner space", "Eur ope"), ("slash", "Europe/London")]:
        pb2 = cli("--region", bad)
        check("cli --region rejects %s exit2 no-stdout" % label, pb2.returncode == 2 and pb2.stdout == "", (pb2.returncode, pb2.stdout[:80], pb2.stderr[:120]))

    # CLI --group-by region (fixture, json agreement, combos, empty).
    pg = cli("--override", FIX, "--group-by", "region")
    check("cli --group-by exit 0", pg.returncode == 0, (pg.returncode, pg.stderr[:200]))
    check("cli --group-by fixture csv", pg.stdout == "region,count\n,1\nAmerica,2\nEtc,1\nEurope,2\n", repr(pg.stdout[:200]))
    pgj = cli("--json", "--override", FIX, "--group-by", "region")
    gjok = False
    if pgj.returncode == 0:
        go = json.loads(pgj.stdout)
        gjok = go.get("total") == 6 and go.get("group_count") == 4 and go.get("groups") == expected_groups
    check("cli --group-by fixture json agrees", gjok, (pgj.returncode, pgj.stdout[:200]))
    pgr = cli("--json", "--override", FIX, "--region", "America", "--group-by", "region")
    grok = False
    if pgr.returncode == 0:
        gro = json.loads(pgr.stdout)
        grok = gro == {"total": 2, "group_count": 1, "groups": [{"region": "America", "count": 2}]}
    check("cli --group-by + --region combo", grok, (pgr.returncode, pgr.stdout[:200], pgr.stderr[:200]))
    pge = cli("--json", "--override", FIX, "--region", "Nowhere", "--group-by", "region")
    geok = False
    if pge.returncode == 0:
        geok = json.loads(pge.stdout) == {"total": 0, "group_count": 0, "groups": []}
    check("cli --group-by empty result json success", geok, (pge.returncode, pge.stdout[:200]))
    pgec = cli("--override", FIX, "--region", "Nowhere", "--group-by", "region")
    check("cli --group-by empty result csv header-only", pgec.returncode == 0 and pgec.stdout == "region,count\n", (pgec.returncode, pgec.stdout[:120]))
    pgl = cli("--json", "--group-by", "region")
    glok = False
    if pgl.returncode == 0:
        glo = json.loads(pgl.stdout)
        glok = glo.get("groups") == tz_rows.group_by_region(rows) and glo.get("total") == len(zones)
    check("cli --group-by live matches API", glok, (pgl.returncode, pgl.stderr[:200]))
    check("cli --group-by bad value exit 2", cli("--group-by", "zone").returncode == 2)
    check("cli --group-by deterministic", cli("--group-by", "region", "--override", FIX).stdout == pg.stdout)

    # CLI --out-dir writes matching files (rows preserved; grouped variant).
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
        pf = cli("--json", "--override", "UTC,Europe/London")
        fok = False
        if pf.returncode == 0:
            fobj = json.loads(pf.stdout)
            fok = [r["zone"] for r in fobj["zones"]] == ["Europe/London", "UTC"] and fobj["count"] == 2
        check("cli --override fixture zones", fok, (pf.returncode, pf.stdout[:200], pf.stderr[:200]))
        # Grouped + filtered out-dir files match grouped stdout.
        gout = os.path.join(td, "gout")
        pgo = cli("--override", FIX, "--region", "Europe", "--group-by", "region", "--out-dir", gout)
        gcsv, gjson = os.path.join(gout, "timezones.csv"), os.path.join(gout, "timezones.json")
        gok = pgo.returncode == 0 and os.path.isfile(gcsv) and os.path.isfile(gjson)
        if gok:
            gok = open(gcsv, encoding="utf-8").read() == "region,count\nEurope,2\n" and json.loads(open(gjson, encoding="utf-8").read()) == {"total": 2, "group_count": 1, "groups": [{"region": "Europe", "count": 2}]}
        check("out-dir grouped+filtered files", gok, (pgo.returncode, pgo.stderr[:200]))
        # Filtered (non-grouped) out-dir.
        rout = os.path.join(td, "rout")
        pro = cli("--override", FIX, "--region", "Etc", "--out-dir", rout)
        rok2 = pro.returncode == 0 and os.path.isfile(os.path.join(rout, "timezones.csv"))
        if rok2:
            rok2 = [r["zone"] for r in csv.DictReader(io.StringIO(open(os.path.join(rout, "timezones.csv"), encoding="utf-8").read()))] == ["Etc/UTC"]
        check("out-dir filtered rows files", rok2, (pro.returncode, pro.stderr[:200]))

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
