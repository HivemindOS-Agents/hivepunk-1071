#!/usr/bin/env python3
"""Self-test for errno_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import errno
import io
import json
import os
import subprocess
import sys
import tempfile

import errno_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "errno_rows.py")
checks = []
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {13: "EACCES", 1: "EPERM", 11: "EAGAIN", 2: "ENOENT", 22: "EINVAL"}
ALIAS = {"EAGAIN": 11, "EWOULDBLOCK": 11, "EPERM": 1, "ENOENT": 2}
rows = tool.build_rows(mapping=FAKE, alias_source=ALIAS)
check("rows sorted numerically", [r["code"] for r in rows], [1, 2, 11, 13, 22])
check("names in code order", [r["name"] for r in rows], ["EPERM", "ENOENT", "EAGAIN", "EACCES", "EINVAL"])
by = {r["name"]: r for r in rows}
check("EPERM row", by["EPERM"], {"code": 1, "name": "EPERM", "is_alias": False, "is_nonblocking_alias": False, "alias_count": 1})
check("EAGAIN alias row", by["EAGAIN"], {"code": 11, "name": "EAGAIN", "is_alias": True, "is_nonblocking_alias": True, "alias_count": 2})
check("ENOENT row", by["ENOENT"], {"code": 2, "name": "ENOENT", "is_alias": False, "is_nonblocking_alias": False, "alias_count": 1})
check("derive default count", tool.derive(5, "EIO"), {"code": 5, "name": "EIO", "is_alias": False, "is_nonblocking_alias": False, "alias_count": 1})
check("derive ewouldblock", tool.derive(11, "EWOULDBLOCK", 2), {"code": 11, "name": "EWOULDBLOCK", "is_alias": True, "is_nonblocking_alias": True, "alias_count": 2})
check("derive explicit count 3", tool.derive(5, "EIO", 3)["is_alias"], True)
# Without alias_source, fake rows get count 1 each (deterministic).
plain = tool.build_rows(mapping=FAKE)
check("fake no alias_source counts", [r["alias_count"] for r in plain], [1, 1, 1, 1, 1])
check("fake no alias_source is_alias", [r["is_alias"] for r in plain], [False] * 5)
check("fake nonblocking still by name", {r["name"]: r for r in plain}["EAGAIN"]["is_nonblocking_alias"], True)

check("prefix EA in code order", [r["name"] for r in tool.build_rows(mapping=FAKE, alias_source=ALIAS, prefix="EA")], ["EAGAIN", "EACCES"])
check("prefix E all", len(tool.build_rows(mapping=FAKE, prefix="E")), 5)
check("prefix case-sensitive", tool.build_rows(mapping=FAKE, prefix="e"), [])
check("prefix no match", tool.build_rows(mapping=FAKE, prefix="ZZZ"), [])
check("min_code 11", [r["code"] for r in tool.build_rows(mapping=FAKE, min_code=11)], [11, 13, 22])
check("min_code 2 inclusive", [r["code"] for r in tool.build_rows(mapping=FAKE, min_code=2)], [2, 11, 13, 22])
check("min_code 0 all", len(tool.build_rows(mapping=FAKE, min_code=0)), 5)
check("min_code negative all", len(tool.build_rows(mapping=FAKE, min_code=-5)), 5)
check("min_code above all", tool.build_rows(mapping=FAKE, min_code=999), [])
check("prefix+min_code combined", [r["name"] for r in tool.build_rows(mapping=FAKE, prefix="EA", min_code=12)], ["EACCES"])
check("empty mapping", tool.build_rows(mapping={}), [])
check("error_names length matches real", len(tool.error_names()), len(errno.errorcode))

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["code", "name", "is_alias", "is_nonblocking_alias", "alias_count"])
check("csv EPERM row", parsed[1], ["1", "EPERM", "false", "false", "1"])
check("csv EAGAIN row", [r for r in parsed[1:] if r[1] == "EAGAIN"][0], ["11", "EAGAIN", "true", "true", "2"])
check("csv row count", len(parsed) - 1, len(FAKE))
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["code", "name", "is_alias", "is_nonblocking_alias", "alias_count"]])

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "errors"])
check("json keys", sorted(payload["errors"][0].keys()), ["alias_count", "code", "is_alias", "is_nonblocking_alias", "name"])
check("json EAGAIN", [r for r in payload["errors"] if r["name"] == "EAGAIN"][0], {"alias_count": 2, "code": 11, "is_alias": True, "is_nonblocking_alias": True, "name": "EAGAIN"})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(mapping=dict(reversed(list(FAKE.items()))), alias_source=dict(reversed(list(ALIAS.items()))))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "errors": []})

# Real-environment checks, adaptive to host interpreter/platform.
real = tool.build_rows()
src = errno.errorcode
check("real codes sorted", [r["code"] for r in real], sorted(src))
check("real count matches errorcode", len(real), len(src))
check("real names match", all(src[r["code"]] == r["name"] for r in real), True)
check("real alias_count >=1", all(r["alias_count"] >= 1 for r in real), True)
check("real is_alias consistent", all(r["is_alias"] == (r["alias_count"] > 1) for r in real), True)
check("real nonblocking consistent", all(r["is_nonblocking_alias"] == (r["name"] in ("EAGAIN", "EWOULDBLOCK")) for r in real), True)
real_by = {r["name"]: r for r in real}
if hasattr(errno, "EAGAIN") and errno.errorcode.get(errno.EAGAIN) == "EAGAIN":
    check("real EAGAIN present", "EAGAIN" in real_by, True)
    if hasattr(errno, "EWOULDBLOCK") and errno.EWOULDBLOCK == errno.EAGAIN:
        check("real EAGAIN alias includes EWOULDBLOCK", real_by["EAGAIN"]["alias_count"] >= 2, True)
        check("real EAGAIN is_alias", real_by["EAGAIN"]["is_alias"], True)
check("real min_code filter", [r["code"] for r in tool.build_rows(min_code=13)], [c for c in sorted(src) if c >= 13])
check("real prefix filter", [r["name"] for r in tool.build_rows(prefix="EACC")], [src[c] for c in sorted(src) if src[c].startswith("EACC")])

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "errors.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True, env=ENV)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["code", "name", "is_alias", "is_nonblocking_alias", "alias_count"])
    check("cli csv sorted numerically", [int(r[0]) for r in cli_rows[1:]], sorted(int(r[0]) for r in cli_rows[1:]))
    check("cli csv count matches real", len(cli_rows) - 1, len(real))

    json_out = os.path.join(tmp, "errors.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--min-code=11", "--prefix", "EA", "--output=" + json_out], capture_output=True, text=True, env=ENV)
    check("cli json+min-code+prefix exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["entities"]))
    check("cli json filtered", all(r["code"] >= 11 and r["name"].startswith("EA") for r in data["errors"]), True)
    check("cli json sorted", [r["code"] for r in data["errors"]], sorted(r["code"] for r in data["errors"]))
    check("cli json names EA-codege11", [r["name"] for r in data["errors"]], [src[c] for c in sorted(src) if c >= 11 and src[c].startswith("EA")])

    p = subprocess.run([sys.executable, TOOL, "--prefix=ENOENT"], capture_output=True, text=True, env=ENV)
    check("cli prefix= exit 0", p.returncode, 0)
    check("cli stdout ENOENT present", "ENOENT" in p.stdout, True)

    p = subprocess.run([sys.executable, TOOL, "--min-code", "0"], capture_output=True, text=True, env=ENV)
    check("cli min-code space form exit 0", p.returncode, 0)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
        (["--output"], "missing output value"),
        (["--min-code"], "missing min-code value"),
        (["--min-code", "abc"], "non-integer min-code"),
        (["--min-code=1.5"], "float min-code"),
        (["--format="], "empty format value"),
        (["--prefix="], "empty prefix value"),
        (["--min-code="], "empty min-code value"),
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
