#!/usr/bin/env python3
"""Self-test for zoneinfo_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import zoneinfo

import zoneinfo_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "zoneinfo_rows.py")
checks = []
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {
    "Europe/London",
    "UTC",
    "America/New_York",
    "Etc/UTC",
    "Asia/Ulaanbaatar",
    "GMT",
    "America/Argentina/Buenos_Aires",
    "CustomZone",
    "Etc/GMT+12",
    "Etc/GMT",
}
rows = tool.build_rows(zones=FAKE)
check("rows sorted", [r["zone"] for r in rows], sorted(FAKE))
by = {r["zone"]: r for r in rows}
check("London row", by["Europe/London"], {"zone": "Europe/London", "region": "Europe", "components": 2, "is_utc": False})
check("UTC row", by["UTC"], {"zone": "UTC", "region": "", "components": 1, "is_utc": True})
check("GMT row", by["GMT"], {"zone": "GMT", "region": "", "components": 1, "is_utc": True})
check("Etc/UTC row", by["Etc/UTC"], {"zone": "Etc/UTC", "region": "Etc", "components": 2, "is_utc": True})
check("Etc/GMT row", by["Etc/GMT"], {"zone": "Etc/GMT", "region": "Etc", "components": 2, "is_utc": True})
check("Etc/GMT+12 row", by["Etc/GMT+12"], {"zone": "Etc/GMT+12", "region": "Etc", "components": 2, "is_utc": False})
check("three-component row", by["America/Argentina/Buenos_Aires"], {"zone": "America/Argentina/Buenos_Aires", "region": "America", "components": 3, "is_utc": False})
check("single custom row", by["CustomZone"], {"zone": "CustomZone", "region": "", "components": 1, "is_utc": False})
check("derive UCT", tool.derive("UCT"), {"zone": "UCT", "region": "", "components": 1, "is_utc": True})
check("derive lowercase etc/utc", tool.derive("etc/utc"), {"zone": "etc/utc", "region": "etc", "components": 2, "is_utc": True})
check("derive Etc/GMT-0", tool.derive("Etc/GMT-0")["is_utc"], True)
check("derive Etc/GMT+0", tool.derive("Etc/GMT+0")["is_utc"], True)
check("derive Europe/Paris not utc", tool.derive("Europe/Paris")["is_utc"], False)
check("derive empty-ish slash", tool.derive("A/"), {"zone": "A/", "region": "A", "components": 2, "is_utc": False})

check("prefix America", [r["zone"] for r in tool.build_rows(zones=FAKE, prefix="America/")], ["America/Argentina/Buenos_Aires", "America/New_York"])
check("prefix Etc/GMT", [r["zone"] for r in tool.build_rows(zones=FAKE, prefix="Etc/GMT")], ["Etc/GMT", "Etc/GMT+12"])
check("prefix case-sensitive", tool.build_rows(zones=FAKE, prefix="europe"), [])
check("prefix no match", tool.build_rows(zones=FAKE, prefix="ZZZ"), [])
check("region America", [r["zone"] for r in tool.build_rows(zones=FAKE, region="America")], ["America/Argentina/Buenos_Aires", "America/New_York"])
check("region Etc", [r["zone"] for r in tool.build_rows(zones=FAKE, region="Etc")], ["Etc/GMT", "Etc/GMT+12", "Etc/UTC"])
check("region Europe", [r["zone"] for r in tool.build_rows(zones=FAKE, region="Europe")], ["Europe/London"])
check("region empty string filter", [r["zone"] for r in tool.build_rows(zones=FAKE, region="")], ["CustomZone", "GMT", "UTC"])
check("region case-sensitive", tool.build_rows(zones=FAKE, region="america"), [])
check("region no match", tool.build_rows(zones=FAKE, region="Nowhere"), [])
check("prefix+region combined hit", [r["zone"] for r in tool.build_rows(zones=FAKE, prefix="America/New", region="America")], ["America/New_York"])
check("prefix+region combined miss", tool.build_rows(zones=FAKE, prefix="America/New", region="Europe"), [])
check("empty set", tool.build_rows(zones=set()), [])
check("empty list", tool.build_rows(zones=[]), [])
check("zone_names length matches real", len(tool.zone_names()), len(zoneinfo.available_timezones()))

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["zone", "region", "components", "is_utc"])
check("csv London row", [r for r in parsed[1:] if r[0] == "Europe/London"][0], ["Europe/London", "Europe", "2", "false"])
check("csv UTC row", [r for r in parsed[1:] if r[0] == "UTC"][0], ["UTC", "", "1", "true"])
check("csv sorted", [r[0] for r in parsed[1:]], sorted(FAKE))
check("csv row count", len(parsed) - 1, len(FAKE))
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["zone", "region", "components", "is_utc"]])

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "zones"])
check("json keys", sorted(payload["zones"][0].keys()), ["components", "is_utc", "region", "zone"])
check("json UTC", [r for r in payload["zones"] if r["zone"] == "UTC"][0], {"components": 1, "is_utc": True, "region": "", "zone": "UTC"})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(zones=set(reversed(sorted(FAKE))))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "zones": []})

real = tool.build_rows()
real_zones = zoneinfo.available_timezones()
check("real zones sorted", [r["zone"] for r in real], sorted(real_zones))
check("real count matches", len(real), len(real_zones))
check("real region consistent", all(r["region"] == (r["zone"].split("/")[0] if "/" in r["zone"] else "") for r in real), True)
check("real components consistent", all(r["components"] == len(r["zone"].split("/")) for r in real), True)
check("real is_utc consistent", all(r["is_utc"] == (r["zone"].lower() in tool.UTC_ZONES) for r in real), True)
check("real region filter Europe", [r["zone"] for r in tool.build_rows(region="Europe")], [z for z in sorted(real_zones) if z.split("/")[0] == "Europe" and "/" in z])
check("real prefix filter", [r["zone"] for r in tool.build_rows(prefix="America/")], [z for z in sorted(real_zones) if z.startswith("America/")])
real_by = {r["zone"]: r for r in real}
if "UTC" in real_zones:
    check("real UTC is_utc", real_by["UTC"]["is_utc"], True)
    check("real UTC components", real_by["UTC"]["components"], 1)
if "Etc/UTC" in real_zones:
    check("real Etc/UTC is_utc", real_by["Etc/UTC"]["is_utc"], True)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "zones.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True, env=ENV)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["zone", "region", "components", "is_utc"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))
    check("cli csv count matches real", len(cli_rows) - 1, len(real))

    json_out = os.path.join(tmp, "zones.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--region=Europe", "--prefix", "Europe/", "--output=" + json_out], capture_output=True, text=True, env=ENV)
    check("cli json+region+prefix exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["zones"]))
    check("cli json filtered", all(r["region"] == "Europe" and r["zone"].startswith("Europe/") for r in data["zones"]), True)
    check("cli json sorted", [r["zone"] for r in data["zones"]], sorted(r["zone"] for r in data["zones"]))

    p = subprocess.run([sys.executable, TOOL, "--region=Etc"], capture_output=True, text=True, env=ENV)
    check("cli region= exit 0", p.returncode, 0)
    check("cli stdout Etc present-or-empty-real-ok", ("Etc" in p.stdout) or (len(real_zones) == 0), True)

    p = subprocess.run([sys.executable, TOOL, "--prefix", "UTC"], capture_output=True, text=True, env=ENV)
    check("cli prefix space form exit 0", p.returncode, 0)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
        (["--output"], "missing output value"),
        (["--region"], "missing region value"),
        (["--format="], "empty format value"),
        (["--prefix="], "empty prefix value"),
        (["--region="], "empty region value"),
        (["--output="], "empty output value"),
    ]:
        p = subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=ENV)
        check("cli %s exit 2" % label, p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "--output", tmp], capture_output=True, text=True, env=ENV)
    check("cli unwritable output exit 2", p.returncode, 2)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
