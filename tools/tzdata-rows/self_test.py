#!/usr/bin/env python3
"""Self-test for tzdata_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

import tzdata_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "tzdata_rows.py")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


FAKE = ["UTC", "Europe/London", "America/Argentina/Buenos_Aires", "Etc/UTC", "Etc/GMT+3", "GMT", "Europe/Paris"]
rows = tool.build_rows(names=FAKE)
check("rows sorted", [r["name"] for r in rows], sorted(FAKE))
by = {r["name"]: r for r in rows}
check("UTC row", by["UTC"], {"name": "UTC", "region": "", "city": "UTC", "is_etc": False, "is_utc": True})
check("Europe/London", by["Europe/London"], {"name": "Europe/London", "region": "Europe", "city": "London", "is_etc": False, "is_utc": False})
check("three-level city is last part", by["America/Argentina/Buenos_Aires"]["city"], "Buenos_Aires")
check("three-level region is first part", by["America/Argentina/Buenos_Aires"]["region"], "America")
check("Etc/UTC is_etc", by["Etc/UTC"]["is_etc"], True)
check("Etc/UTC is_utc", by["Etc/UTC"]["is_utc"], True)
check("Etc/GMT+3 is_etc not utc", (by["Etc/GMT+3"]["is_etc"], by["Etc/GMT+3"]["is_utc"]), (True, False))
check("GMT is_utc", by["GMT"]["is_utc"], True)
check("Europe/Paris not etc/utc", (by["Europe/Paris"]["is_etc"], by["Europe/Paris"]["is_utc"]), (False, False))

prefixed = tool.build_rows(names=FAKE, prefix="Europe/")
check("prefix filter", [r["name"] for r in prefixed], ["Europe/London", "Europe/Paris"])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["name", "region", "city", "is_etc", "is_utc"])
check("csv UTC row", [r for r in parsed[1:] if r[0] == "UTC"][0], ["UTC", "", "UTC", "false", "true"])
check("csv Etc/UTC row", [r for r in parsed[1:] if r[0] == "Etc/UTC"][0], ["Etc/UTC", "Etc", "UTC", "true", "true"])
check("csv row count", len(parsed) - 1, len(FAKE))

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(FAKE))
check("json keys", sorted(payload["timezones"][0].keys()), ["city", "is_etc", "is_utc", "name", "region"])
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(names=list(reversed(FAKE)))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "timezones": []})
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["name", "region", "city", "is_etc", "is_utc"]])

# Real-environment checks, adaptive to the host tzdata database.
real = tool.build_rows()
real_names = [r["name"] for r in real]
check("real names sorted", real_names, sorted(real_names))
check("real names unique", len(set(real_names)) == len(real_names), True)
check("real derivation consistent", all(r["region"] == (r["name"].split("/")[0] if "/" in r["name"] else "") and r["city"] == r["name"].split("/")[-1] for r in real), True)
if "Europe/London" in real_names:
    r = {x["name"]: x for x in real}["Europe/London"]
    check("real Europe/London region/city", (r["region"], r["city"]), ("Europe", "London"))
if "UTC" in real_names:
    check("real UTC is_utc", {x["name"]: x for x in real}["UTC"]["is_utc"], True)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "tz.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["name", "region", "city", "is_etc", "is_utc"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))

    json_out = os.path.join(tmp, "tz.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--output=" + json_out], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["timezones"]))
    check("cli json sorted", [m["name"] for m in data["timezones"]], sorted(m["name"] for m in data["timezones"]))
    check("cli json matches csv count", data["count"], len(cli_rows) - 1)

    p = subprocess.run([sys.executable, TOOL, "--prefix", "Europe/"], capture_output=True, text=True)
    check("cli prefix exit 0", p.returncode, 0)
    check("cli prefix only Europe/", all(r.split(",")[0].startswith("Europe/") for r in p.stdout.strip().splitlines()[1:]), True)

    p = subprocess.run([sys.executable, TOOL, "--format", "yaml"], capture_output=True, text=True)
    check("cli bad format exit 2", p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "--nope"], capture_output=True, text=True)
    check("cli unknown flag exit 2", p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "positional"], capture_output=True, text=True)
    check("cli positional exit 2", p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "--output", tmp], capture_output=True, text=True)
    check("cli unwritable output exit 2", p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "--prefix"], capture_output=True, text=True)
    check("cli missing value exit 2", p.returncode, 2)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
