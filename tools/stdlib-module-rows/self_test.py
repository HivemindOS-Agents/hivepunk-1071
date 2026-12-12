#!/usr/bin/env python3
"""Self-test for stdlib_module_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

import stdlib_module_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "stdlib_module_rows.py")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


class FakeSpec:
    def __init__(self, locations):
        self.submodule_search_locations = locations


def fake_finder(name):
    table = {"pkg": ["x"], "mod": None}
    if name not in table:
        return None
    return FakeSpec(table[name])


# Unit checks with a fake spec finder (deterministic everywhere).
rows = tool.build_rows(names=["mod", "pkg", "ghost"], find_spec=fake_finder)
check("rows sorted by name", [r["name"] for r in rows], ["ghost", "mod", "pkg"])
check("no spec -> None", rows[0]["is_package"], None)
check("spec without locations -> False", rows[1]["is_package"], False)
check("spec with locations -> True", rows[2]["is_package"], True)

prefixed = tool.build_rows(names=["os", "os.path", "sys"], prefix="os", find_spec=fake_finder)
check("prefix filter", [r["name"] for r in prefixed], ["os", "os.path"])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["name", "is_package"])
check("csv rows", parsed[1:], [["ghost", ""], ["mod", "false"], ["pkg", "true"]])

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], 3)
check("json null for unknown", payload["modules"][0]["is_package"], None)
check("json true for package", payload["modules"][2]["is_package"], True)

# Real-environment checks (adapt to whatever Python runs this).
real = tool.build_rows()
real_names = [r["name"] for r in real]
check("real names sorted", real_names, sorted(real_names))
check("real names non-empty", len(real_names) > 0, True)
check("sys listed", "sys" in real_names, True)
by_name = {r["name"]: r["is_package"] for r in real}
if "json" in by_name and by_name["json"] is not None:
    check("json is a package (when spec found)", by_name["json"], True)
if "os" in by_name and by_name["os"] is not None:
    check("os is not a package (when spec found)", by_name["os"], False)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "modules.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["name", "is_package"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))
    check("cli csv has sys", any(r[0] == "sys" for r in cli_rows[1:]), True)

    json_out = os.path.join(tmp, "modules.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--output=" + json_out], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["modules"]))
    check("cli json sorted", [m["name"] for m in data["modules"]], sorted(m["name"] for m in data["modules"]))

    p = subprocess.run([sys.executable, TOOL, "--prefix", "sys"], capture_output=True, text=True)
    check("cli prefix exit 0", p.returncode, 0)
    check("cli prefix only sys...", all(r.split(",")[0].startswith("sys") for r in p.stdout.strip().splitlines()[1:]), True)

    p = subprocess.run([sys.executable, TOOL, "--format", "yaml"], capture_output=True, text=True)
    check("cli bad format exit 2", p.returncode, 2)

    p = subprocess.run([sys.executable, TOOL, "--nope"], capture_output=True, text=True)
    check("cli unknown flag exit 2", p.returncode, 2)

    p = subprocess.run([sys.executable, TOOL, "positional"], capture_output=True, text=True)
    check("cli positional exit 2", p.returncode, 2)

    p = subprocess.run([sys.executable, TOOL, "--output", tmp], capture_output=True, text=True)
    check("cli unwritable output exit 2", p.returncode, 2)

failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
