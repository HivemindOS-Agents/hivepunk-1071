#!/usr/bin/env python3
"""Self-test for signal_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import os
import signal
import subprocess
import sys
import tempfile

import signal_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "signal_rows.py")
checks = []
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {"SIGTERM": 15, "SIGINT": 2, "SIGHUP": 1, "SIGUSR1": 10, "SIGALRM": 14}
VALID = {1, 2, 14, 15}
rows = tool.build_rows(members=FAKE, valid=VALID)
check("rows sorted numerically", [r["number"] for r in rows], [1, 2, 10, 14, 15])
check("names in number order", [r["name"] for r in rows], ["SIGHUP", "SIGINT", "SIGUSR1", "SIGALRM", "SIGTERM"])
by = {r["name"]: r for r in rows}
check("SIGINT row", by["SIGINT"], {"number": 2, "name": "SIGINT", "is_valid_signal": True})
check("SIGUSR1 invalid-in-fake row", by["SIGUSR1"], {"number": 10, "name": "SIGUSR1", "is_valid_signal": False})
check("SIGHUP row", by["SIGHUP"], {"number": 1, "name": "SIGHUP", "is_valid_signal": True})
check("derive default", tool.derive(9, "SIGKILL"), {"number": 9, "name": "SIGKILL", "is_valid_signal": False})
check("derive valid", tool.derive(9, "SIGKILL", True), {"number": 9, "name": "SIGKILL", "is_valid_signal": True})
check("pairs input sorted", [r["name"] for r in tool.build_rows(members=[("SIGINT", 2), ("SIGHUP", 1)], valid={1})], ["SIGHUP", "SIGINT"])
check("pairs valid flag", [r["is_valid_signal"] for r in tool.build_rows(members=[("SIGINT", 2), ("SIGHUP", 1)], valid={1})], [True, False])

class FakeSig:
    def __init__(self, name, value):
        self.name = name
        self.value = value

fake_objs = [FakeSig("SIGTERM", 15), FakeSig("SIGINT", 2)]
check("enum-like input", [r["name"] for r in tool.build_rows(members=fake_objs, valid={2})], ["SIGINT", "SIGTERM"])
check("enum-like valid", [r["is_valid_signal"] for r in tool.build_rows(members=fake_objs, valid={2})], [True, False])
check("valid as enum-like", [r["is_valid_signal"] for r in tool.build_rows(members=FAKE, valid=[FakeSig("x", 2)])], [False, True, False, False, False])
plain = tool.build_rows(members=FAKE)
check("fake no valid -> all false", [r["is_valid_signal"] for r in plain], [False] * 5)
check("prefix SIGU", [r["name"] for r in tool.build_rows(members=FAKE, valid=VALID, prefix="SIGU")], ["SIGUSR1"])
check("prefix SIG all", len(tool.build_rows(members=FAKE, prefix="SIG")), 5)
check("prefix case-sensitive", tool.build_rows(members=FAKE, prefix="sig"), [])
check("prefix no match", tool.build_rows(members=FAKE, prefix="ZZZ"), [])
check("min_num 10", [r["number"] for r in tool.build_rows(members=FAKE, min_num=10)], [10, 14, 15])
check("min_num 2 inclusive", [r["number"] for r in tool.build_rows(members=FAKE, min_num=2)], [2, 10, 14, 15])
check("min_num 0 all", len(tool.build_rows(members=FAKE, min_num=0)), 5)
check("min_num negative all", len(tool.build_rows(members=FAKE, min_num=-5)), 5)
check("min_num above all", tool.build_rows(members=FAKE, min_num=999), [])
check("prefix+min_num combined", [r["name"] for r in tool.build_rows(members=FAKE, prefix="SIG", min_num=15)], ["SIGTERM"])
check("prefix+min_num SIGA/14", [r["name"] for r in tool.build_rows(members=FAKE, prefix="SIGA", min_num=14)], ["SIGALRM"])
check("prefix+min_num SIGA/15 empty", tool.build_rows(members=FAKE, prefix="SIGA", min_num=15), [])
check("prefix+min_num combined miss", tool.build_rows(members=FAKE, prefix="SIGA", min_num=99), [])
check("empty mapping", tool.build_rows(members={}, valid=set()), [])
check("empty list", tool.build_rows(members=[], valid=set()), [])
check("duplicate numbers tie-break by name", [r["name"] for r in tool.build_rows(members={"B": 5, "A": 5}, valid=set())], ["A", "B"])
check("signal_names length matches real", len(tool.signal_names()), len(list(signal.Signals)))
csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["number", "name", "is_valid_signal"])
check("csv first row", parsed[1], ["1", "SIGHUP", "true"])
check("csv SIGUSR1 row", [r for r in parsed[1:] if r[1] == "SIGUSR1"][0], ["10", "SIGUSR1", "false"])
check("csv row count", len(parsed) - 1, len(FAKE))
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["number", "name", "is_valid_signal"]])
payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "signals"])
check("json keys", sorted(payload["signals"][0].keys()), ["is_valid_signal", "name", "number"])
check("json SIGINT", [r for r in payload["signals"] if r["name"] == "SIGINT"][0], {"is_valid_signal": True, "name": "SIGINT", "number": 2})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(members=dict(reversed(list(FAKE.items()))), valid=set(reversed(sorted(VALID))))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "signals": []})
real = tool.build_rows()
real_members = list(signal.Signals)
check("real count matches Signals", len(real), len(real_members))
check("real numbers sorted", [r["number"] for r in real], sorted(r["number"] for r in real))
check("real names match numbers", {m.name: int(m.value) for m in real_members if sum(1 for x in real_members if int(x.value) == int(m.value)) == 1} == {r["name"]: r["number"] for r in real if sum(1 for x in real if x["number"] == r["number"]) == 1}, True)
check("real names set matches", {r["name"] for r in real}, {m.name for m in real_members})
check("real numbers multiset matches", sorted(r["number"] for r in real), sorted(int(m.value) for m in real_members))
if hasattr(signal, "valid_signals"):
    try:
        valid_real = {tool._as_int(v) for v in signal.valid_signals()}
        check("real is_valid consistent", all(r["is_valid_signal"] == (r["number"] in valid_real) for r in real), True)
    except Exception:
        check("real is_valid fallback all false", all(not r["is_valid_signal"] for r in real), True)
else:
    check("real is_valid no-fn all false", all(not r["is_valid_signal"] for r in real), True)
check("real min_num filter", [r["number"] for r in tool.build_rows(min_num=14)], [r["number"] for r in real if r["number"] >= 14])
check("real prefix filter", [r["name"] for r in tool.build_rows(prefix="SIGI")], [r["name"] for r in real if r["name"].startswith("SIGI")])
for nm in ("SIGINT", "SIGTERM"):
    if nm in {m.name for m in real_members}:
        check("real %s present" % nm, nm in {r["name"] for r in real}, True)
with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "signals.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True, env=ENV)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["number", "name", "is_valid_signal"])
    check("cli csv sorted numerically", [int(r[0]) for r in cli_rows[1:]], sorted(int(r[0]) for r in cli_rows[1:]))
    check("cli csv count matches real", len(cli_rows) - 1, len(real))
    check("cli csv bool cells", all(r[2] in ("true", "false") for r in cli_rows[1:]), True)
    json_out = os.path.join(tmp, "signals.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--min-num=14", "--prefix", "SIG", "--output=" + json_out], capture_output=True, text=True, env=ENV)
    check("cli json+min-num+prefix exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["signals"]))
    check("cli json filtered", all(r["number"] >= 14 and r["name"].startswith("SIG") for r in data["signals"]), True)
    check("cli json sorted", [r["number"] for r in data["signals"]], sorted(r["number"] for r in data["signals"]))
    check("cli json names match real filter", [r["name"] for r in data["signals"]], [r["name"] for r in real if r["number"] >= 14 and r["name"].startswith("SIG")])
    p = subprocess.run([sys.executable, TOOL, "--prefix=SIGINT"], capture_output=True, text=True, env=ENV)
    check("cli prefix= exit 0", p.returncode, 0)
    check("cli stdout SIGINT present-or-absent-real-ok", ("SIGINT" in p.stdout) or ("SIGINT" not in {m.name for m in real_members}), True)
    p = subprocess.run([sys.executable, TOOL, "--min-num", "0"], capture_output=True, text=True, env=ENV)
    check("cli min-num space form exit 0", p.returncode, 0)
    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
        (["--output"], "missing output value"),
        (["--min-num"], "missing min-num value"),
        (["--min-num", "abc"], "non-integer min-num"),
        (["--min-num=1.5"], "float min-num"),
        (["--format="], "empty format value"),
        (["--prefix="], "empty prefix value"),
        (["--min-num="], "empty min-num value"),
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
