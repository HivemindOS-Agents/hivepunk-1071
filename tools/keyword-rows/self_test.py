#!/usr/bin/env python3
"""Self-test for keyword_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import keyword
import os
import subprocess
import sys
import tempfile

import keyword_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "keyword_rows.py")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


FAKE_HARD = ["return", "class", "True", "and", "for"]
FAKE_SOFT = ["match", "case", "_"]
rows = tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT)
check("rows sorted union", [r["name"] for r in rows], sorted(set(FAKE_HARD) | set(FAKE_SOFT)))
by = {r["name"]: r for r in rows}
check("class row", by["class"], {"name": "class", "is_soft_keyword": False, "is_hard_keyword": True})
check("True row", by["True"], {"name": "True", "is_soft_keyword": False, "is_hard_keyword": True})
check("return is_hard", by["return"]["is_hard_keyword"], True)
check("return not soft", by["return"]["is_soft_keyword"], False)
check("match row", by["match"], {"name": "match", "is_soft_keyword": True, "is_hard_keyword": False})
check("case row", by["case"], {"name": "case", "is_soft_keyword": True, "is_hard_keyword": False})
check("_ row", by["_"], {"name": "_", "is_soft_keyword": True, "is_hard_keyword": False})
check("derive hard", tool.derive("pass", {"pass"}, set()), {"name": "pass", "is_soft_keyword": False, "is_hard_keyword": True})
check("derive soft", tool.derive("type", set(), {"type"}), {"name": "type", "is_soft_keyword": True, "is_hard_keyword": False})
check("derive neither", tool.derive("lambda_", set(), set()), {"name": "lambda_", "is_soft_keyword": False, "is_hard_keyword": False})
check("derive both (overlapping fake lists)", tool.derive("both", {"both"}, {"both"}), {"name": "both", "is_soft_keyword": True, "is_hard_keyword": True})
check("duplicates deduped", [r["name"] for r in tool.build_rows(hard=["and", "and"], soft=["and", "_"])], ["_", "and"])

check("prefix c", [r["name"] for r in tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT, prefix="c")], ["case", "class"])
check("prefix m", [r["name"] for r in tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT, prefix="m")], ["match"])
check("prefix T case-sensitive", [r["name"] for r in tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT, prefix="T")], ["True"])
check("prefix empty no filter", len(tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT, prefix="")), len(set(FAKE_HARD) | set(FAKE_SOFT)))
check("prefix no match", tool.build_rows(hard=FAKE_HARD, soft=FAKE_SOFT, prefix="zzz"), [])
check("empty lists", tool.build_rows(hard=[], soft=[]), [])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["name", "is_soft_keyword", "is_hard_keyword"])
check("csv class row", [r for r in parsed[1:] if r[0] == "class"][0], ["class", "false", "true"])
check("csv match row", [r for r in parsed[1:] if r[0] == "match"][0], ["match", "true", "false"])
check("csv _ row", [r for r in parsed[1:] if r[0] == "_"][0], ["_", "true", "false"])
check("csv row count", len(parsed) - 1, len(set(FAKE_HARD) | set(FAKE_SOFT)))

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "keywords"])
check("json keys", sorted(payload["keywords"][0].keys()), ["is_hard_keyword", "is_soft_keyword", "name"])
check("json class", [r for r in payload["keywords"] if r["name"] == "class"][0], {"is_hard_keyword": True, "is_soft_keyword": False, "name": "class"})
check("json match", [r for r in payload["keywords"] if r["name"] == "match"][0], {"is_hard_keyword": False, "is_soft_keyword": True, "name": "match"})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(hard=list(reversed(FAKE_HARD)), soft=list(reversed(FAKE_SOFT)))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "keywords": []})
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["name", "is_soft_keyword", "is_hard_keyword"]])

# Real-environment checks, adaptive to the host interpreter's keyword lists.
real = tool.build_rows()
real_soft = set(getattr(keyword, "softkwlist", []))
real_hard = set(keyword.kwlist)
real_names = [r["name"] for r in real]
check("real names sorted union", real_names, sorted(real_hard | real_soft))
check("real count matches union", len(real), len(real_hard | real_soft))
check("real names unique", len(set(real_names)) == len(real_names), True)
check("real derivation consistent", all(r["is_soft_keyword"] == (r["name"] in real_soft) and r["is_hard_keyword"] == (r["name"] in real_hard) for r in real), True)
check("real has hard keywords", any(r["is_hard_keyword"] for r in real), True)
check("keywords() sorted union", tool.keywords(), sorted(real_hard | real_soft))
if "class" in real_hard:
    r = {x["name"]: x for x in real}["class"]
    check("real class is_hard", r["is_hard_keyword"], True)
if real_soft:
    check("real has soft keywords", any(r["is_soft_keyword"] for r in real), True)
    sample = sorted(real_soft)[0]
    check("real sample soft is_soft", {x["name"]: x for x in real}[sample]["is_soft_keyword"], True)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "keywords.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["name", "is_soft_keyword", "is_hard_keyword"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))
    check("cli csv count matches real", len(cli_rows) - 1, len(real))

    json_out = os.path.join(tmp, "keywords.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--output=" + json_out], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["keywords"]))
    check("cli json sorted", [m["name"] for m in data["keywords"]], sorted(m["name"] for m in data["keywords"]))
    check("cli json matches csv count", data["count"], len(cli_rows) - 1)

    p = subprocess.run([sys.executable, TOOL, "--prefix", "c"], capture_output=True, text=True)
    check("cli prefix exit 0", p.returncode, 0)
    lines = [r for r in p.stdout.strip().splitlines()[1:] if r] if p.stdout.strip() else []
    check("cli prefix only c*", all(r.split(",")[0].startswith("c") for r in lines), True)

    p = subprocess.run([sys.executable, TOOL, "--prefix=m"], capture_output=True, text=True)
    check("cli prefix= exit 0", p.returncode, 0)
    check("cli prefix= only m*", all(r.split(",")[0].startswith("m") for r in p.stdout.strip().splitlines()[1:] if r), True)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
        (["--output"], "missing output value"),
        (["--format="], "empty format value"),
        (["--prefix="], "empty prefix value"),
    ]:
        p = subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True)
        check("cli %s exit 2" % label, p.returncode, 2)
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
