#!/usr/bin/env python3
"""Self-test for tzdata_rows.py. Run alone, no args, no network. Exit 0 only if all pass."""
import csv, io, json, os, subprocess, sys, tempfile, zoneinfo
import tzdata_rows as tool
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "tzdata_rows.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
checks = []
def check(name, got, want): checks.append((name, got, want))

FAKE = ["Europe/London", "America/New_York", "UTC", "EST5EDT", "Etc/UTC", "America/Chicago", "Asia/Tokyo", "CET"]
rows = tool.build_rows(entries=FAKE)
check("fake sorted", [r["name"] for r in rows], sorted(FAKE))
by = {r["name"]: r for r in rows}
check("region America", by["America/New_York"], {"name": "America/New_York", "region": "America"})
check("region Europe", by["Europe/London"]["region"], "Europe")
check("region UTC bare", by["UTC"]["region"], "UTC")
check("region Etc/UTC", by["Etc/UTC"]["region"], "Etc")
check("region null EST5EDT", by["EST5EDT"]["region"], None)
check("region null CET", by["CET"]["region"], None)
check("derive_region slash deep", tool.derive_region("America/Argentina/Buenos_Aires"), "America")
check("derive_region empty", tool.derive_region(""), None)
check("derive_region None", tool.derive_region(None), None)
# fake forms
check("dict entries", tool.build_rows(entries=[{"name": "Europe/Paris", "region": "Europe"}, {"name": "UTC"}]), [{"name": "Europe/Paris", "region": "Europe"}, {"name": "UTC", "region": "UTC"}])
check("pair entries", [r["region"] for r in tool.build_rows(entries=[("Asia/Tokyo", "Asia"), ("GMT", None)])], ["Asia", None])
check("mapping entries str region", tool.build_rows(entries={"Asia/Tokyo": "Asia", "UTC": None}), [{"name": "Asia/Tokyo", "region": "Asia"}, {"name": "UTC", "region": "UTC"}])
check("dedup", len(tool.build_rows(entries=["UTC", "UTC"])), 1)
check("empty", tool.build_rows(entries=[]), [])
# filters
check("prefix America", [r["name"] for r in tool.build_rows(entries=FAKE, prefix="America/")], ["America/Chicago", "America/New_York"])
check("prefix case-sensitive", tool.build_rows(entries=FAKE, prefix="america"), [])
check("region America", [r["name"] for r in tool.build_rows(entries=FAKE, region="America")], ["America/Chicago", "America/New_York"])
check("region UTC", [r["name"] for r in tool.build_rows(entries=FAKE, region="UTC")], ["UTC"])
check("region Etc", [r["name"] for r in tool.build_rows(entries=FAKE, region="Etc")], ["Etc/UTC"])
check("exact UTC", tool.build_rows(entries=FAKE, exact="UTC"), [{"name": "UTC", "region": "UTC"}])
check("exact miss", tool.build_rows(entries=FAKE, exact="America"), [])
check("prefix+region", [r["name"] for r in tool.build_rows(entries=FAKE, prefix="America/Ch", region="America")], ["America/Chicago"])
check("prefix+region miss", tool.build_rows(entries=FAKE, prefix="America", region="Europe"), [])
check("exact+region hit", len(tool.build_rows(entries=FAKE, exact="Etc/UTC", region="Etc")), 1)
check("exact+region miss", tool.build_rows(entries=FAKE, exact="Etc/UTC", region="UTC"), [])
check("filter_rows direct", [r["name"] for r in tool.filter_rows(rows, region="Asia")], ["Asia/Tokyo"])
# render
parsed = list(csv.reader(io.StringIO(tool.render_csv(rows))))
check("csv header", parsed[0], ["name", "region"])
check("csv UTC row", [r for r in parsed if r[0] == "UTC"][0], ["UTC", "UTC"])
check("csv null empty", [r for r in parsed if r[0] == "EST5EDT"][0], ["EST5EDT", ""])
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["name", "region"]])
payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json keys", sorted(payload.keys()), ["count", "rows"])
check("json row keys", sorted(payload["rows"][0].keys()), ["name", "region"])
check("json null", [r for r in payload["rows"] if r["name"] == "CET"][0]["region"], None)
check("json empty", json.loads(tool.render_json([])), {"count": 0, "rows": []})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(entries=list(reversed(FAKE)))))
# real
real = tool.build_rows()
try:
    real_names = sorted(zoneinfo.available_timezones())
except Exception:
    real_names = []
check("real count matches zoneinfo", len(real), len(real_names))
check("real sorted", [r["name"] for r in real], real_names)
check("real region derivation", all(r["region"] == tool.derive_region(r["name"]) for r in real), True)
check("real UTC if present", ("UTC" not in real_names) or ({r["name"]: r["region"] for r in real}["UTC"] == "UTC"), True)
check("real prefix filter", [r["name"] for r in tool.build_rows(prefix="America/")], [n for n in real_names if n.startswith("America/")])
check("real region filter", [r["name"] for r in tool.build_rows(region="Europe")][:3], [n for n in real_names if tool.derive_region(n) == "Europe"][:3])
check("real exact filter", tool.build_rows(exact="UTC"), [r for r in real if r["name"] == "UTC"])
# CLI in temp dirs
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "tz.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", out], capture_output=True, text=True, env=ENV)
    check("cli csv exit 0", p.returncode, 0)
    with open(out, encoding="utf-8") as fh: cli = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli[0], ["name", "region"])
    check("cli csv count", len(cli) - 1, len(real_names))
    check("cli csv sorted", [r[0] for r in cli[1:]][:5], real_names[:5])
    jout = os.path.join(tmp, "tz.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--region=America", "--prefix", "America/", "--output=" + jout], capture_output=True, text=True, env=ENV)
    check("cli json exit 0", p.returncode, 0)
    with open(jout, encoding="utf-8") as fh: data = json.load(fh)
    check("cli json count matches", data["count"], len(data["rows"]))
    check("cli json filtered", all(r["region"] == "America" and r["name"].startswith("America/") for r in data["rows"]), True)
    check("cli json expected", [r["name"] for r in data["rows"]], [n for n in real_names if n.startswith("America/")])
    p = subprocess.run([sys.executable, TOOL, "--exact=UTC"], capture_output=True, text=True, env=ENV)
    check("cli exact= exit 0", p.returncode, 0)
    check("cli exact stdout contains UTC iff real", ("UTC" in p.stdout) == ("UTC" in real_names), True)
    p = subprocess.run([sys.executable, TOOL, "--exact", "UTC"], capture_output=True, text=True, env=ENV)
    check("cli exact space exit 0", p.returncode, 0)
    for args, label in [(["--format", "yaml"], "bad format"), (["--nope"], "unknown"), (["positional"], "positional"), (["--prefix"], "missing prefix"), (["--region"], "missing region"), (["--exact"], "missing exact"), (["--output"], "missing output"), (["--format="], "empty format"), (["--prefix="], "empty prefix"), (["--region="], "empty region"), (["--exact="], "empty exact"), (["--output="], "empty output")]:
        p = subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=ENV)
        check("cli %s exit 2" % label, p.returncode, 2)
    p = subprocess.run([sys.executable, TOOL, "--output", tmp], capture_output=True, text=True, env=ENV)
    check("cli unwritable exit 2", p.returncode, 2)
failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures: print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks))); sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks)); sys.exit(0)
