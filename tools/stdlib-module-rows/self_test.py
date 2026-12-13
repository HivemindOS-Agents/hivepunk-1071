#!/usr/bin/env python3
"""Self-test for stdlib_module_rows.py. Run alone, no args, no network.

Fake-entry unit checks in-process, plus real stdlib and CLI
checks (temp dirs, both --flag value and --flag=value, exit 0/2).
Exits 0 only when every check passes.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_module_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "stdlib_module_rows.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


def cli(args, cwd):
    return subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=ENV, cwd=cwd)


# --- fake entries: sorting + derivation ---
fake = {"json": True, "os": False, "email": True, "sys": False, "mystery": None}
rows = tool.build_rows(fake)
check("sorted by name", [r["name"] for r in rows], ["email", "json", "mystery", "os", "sys"])
by = {r["name"]: r for r in rows}
check("json package row", by["json"], {"name": "json", "is_package": True})
check("os module row", by["os"], {"name": "os", "is_package": False})
check("mystery unknown row", by["mystery"], {"name": "mystery", "is_package": None})
check("derive helper", tool.derive("json", True), {"name": "json", "is_package": True})
check("derive default None", tool.derive("x"), {"name": "x", "is_package": None})
check("list of names -> None pkg", [(r["name"], r["is_package"]) for r in tool.build_rows(["b", "a"])], [("a", None), ("b", None)])
check("pairs input sorted", [(r["name"], r["is_package"]) for r in tool.build_rows([("b", False), ("a", True)])], [("a", True), ("b", False)])
check("dict input", [(r["name"], r["is_package"]) for r in tool.build_rows([{"name": "z", "is_package": True}, {"name": "y", "is_package": False}])], [("y", False), ("z", True)])
check("packages override set", [(r["name"], r["is_package"]) for r in tool.build_rows(["a", "b"], packages={"a"})], [("a", True), ("b", None)])
check("empty mapping", tool.build_rows({}), [])
check("empty list", tool.build_rows([]), [])

# --- filters (AND) ---
check("prefix j", [r["name"] for r in tool.filter_rows(rows, prefix="j")], ["json"])
check("prefix case-sensitive", tool.filter_rows(rows, prefix="J"), [])
check("package-only", [r["name"] for r in tool.filter_rows(rows, package_only=True)], ["email", "json"])
check("prefix+package-only hit", [r["name"] for r in tool.filter_rows(rows, prefix="j", package_only=True)], ["json"])
check("prefix+package-only miss", tool.filter_rows(rows, prefix="o", package_only=True), [])
check("build_rows prefix kw", [r["name"] for r in tool.build_rows(fake, prefix="e")], ["email"])
check("build_rows package_only kw", [r["name"] for r in tool.build_rows(fake, package_only=True)], ["email", "json"])

# --- rendering fake rows ---
csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["name", "is_package"])
check("csv header line exact", csv_text.splitlines()[0], "name,is_package")
check("csv rows", parsed[1:], [["email", "true"], ["json", "true"], ["mystery", ""], ["os", "false"], ["sys", "false"]])
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["name", "is_package"]])
payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "rows"])
check("json keys", sorted(payload["rows"][0].keys()), ["is_package", "name"])
check("json null for unknown", payload["rows"][2], {"name": "mystery", "is_package": None})
check("json empty", json.loads(tool.render_json([])), {"count": 0, "rows": []})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(dict(reversed(list(fake.items()))))))

# --- real stdlib ---
real = tool.build_rows()
check("real non-empty", len(real) > 50, True)
check("real sorted", [r["name"] for r in real], sorted(r["name"] for r in real))
check("real names unique", len({r["name"] for r in real}), len(real))
real_by = {r["name"]: r for r in real}
expected_names = sorted(getattr(sys, "stdlib_module_names", None) or tool.module_names())
check("real names match module_names()", [r["name"] for r in real], expected_names)
check("real json is package-or-None", real_by.get("json", {}).get("is_package") in (True, None), True)
check("real some packages", any(r["is_package"] is True for r in real), True)
check("real some non-packages", any(r["is_package"] is False for r in real), True)
check("real is_package only bool/None", all(r["is_package"] in (True, False, None) for r in real), True)
for nm in ("os", "sys", "json"):
    if nm in expected_names:
        check("real %s present" % nm, nm in real_by, True)
check("real prefix filter", [r["name"] for r in tool.build_rows(prefix="json")], [r["name"] for r in real if r["name"].startswith("json")])
check("real package-only all true", all(r["is_package"] is True for r in tool.filter_rows(real, package_only=True)), True)
check("real package-only is subset", len(tool.filter_rows(real, package_only=True)) >= 20, True)

# --- CLI ---
with tempfile.TemporaryDirectory() as tmp:
    p = cli([], cwd=tmp)
    check("cli default csv exit 0", p.returncode, 0)
    check("cli default header", p.stdout.splitlines()[0] if p.stdout else "", "name,is_package")
    p = cli(["--format", "json", "--prefix", "json"], cwd=tmp)
    data = json.loads(p.stdout) if p.returncode == 0 else {}
    check("cli json+prefix exit 0", p.returncode, 0)
    check("cli json prefix all start json", data.get("count", 0) >= 1 and all(r["name"].startswith("json") for r in data.get("rows", [])), True)
    p = cli(["--format=json", "--prefix=json", "--package-only"], cwd=tmp)
    data = json.loads(p.stdout) if p.returncode == 0 else {}
    check("cli = form + package-only", (p.returncode, all(r["is_package"] is True for r in data.get("rows", [{"is_package": False}]))), (0, True))
    p = cli(["--package-only=false", "--prefix", "os"], cwd=tmp)
    check("cli package-only=false keeps os", (p.returncode, "os" in p.stdout), (0, True))
    p = cli(["--package-only=true", "--format", "csv"], cwd=tmp)
    lines = list(csv.reader(io.StringIO(p.stdout)))
    check("cli package-only=true csv all true", (p.returncode, all(r[1] == "true" for r in lines[1:]) and len(lines) > 1), (0, True))
    out = os.path.join(tmp, "mods.csv")
    p = cli(["--prefix=json", "--output", out], cwd=tmp)
    with open(out, encoding="utf-8") as fh:
        written = fh.read()
    check("cli --output file", (p.returncode, p.stdout, written.startswith("name,is_package")), (0, "", True))
    p = cli(["--prefix", "no-such-module-xyz"], cwd=tmp)
    check("cli no matches exit 0 header only", (p.returncode, p.stdout.strip().splitlines()), (0, ["name,is_package"]))
    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--format="], "empty format"),
        (["--prefix="], "empty prefix"),
        (["--prefix"], "missing prefix value"),
        (["--output"], "missing output value"),
        (["--output="], "empty output"),
        (["--package-only=maybe"], "bad package-only value"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
    ]:
        check("cli %s exit 2" % label, cli(args, cwd=tmp).returncode, 2)
    p = cli(["--output", tmp], cwd=tmp)
    check("cli unwritable output exit 2", p.returncode, 2)

failures = [(n, g_, w) for n, g_, w in checks if g_ != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
