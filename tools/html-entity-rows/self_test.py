#!/usr/bin/env python3
"""Self-test for html_entity_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import html.entities
import io
import json
import os
import subprocess
import sys
import tempfile

import html_entity_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "html_entity_rows.py")
checks = []
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {"amp": 38, "copy": 169, "AElig": 198, "lt": 60, "quot": 34, "euro": 8364, "alpha": 945}
rows = tool.build_rows(mapping=FAKE)
check("rows sorted by name", [r["name"] for r in rows], sorted(FAKE))
by = {r["name"]: r for r in rows}
check("amp row", by["amp"], {"name": "amp", "codepoint": 38, "character": "&", "is_ascii": True, "hex": "0026"})
check("lt row", by["lt"], {"name": "lt", "codepoint": 60, "character": "<", "is_ascii": True, "hex": "003C"})
check("quot hex", by["quot"]["hex"], "0022")
check("copy row", by["copy"], {"name": "copy", "codepoint": 169, "character": chr(169), "is_ascii": False, "hex": "00A9"})
check("AElig row", by["AElig"], {"name": "AElig", "codepoint": 198, "character": chr(198), "is_ascii": False, "hex": "00C6"})
check("euro hex >4 digits", by["euro"]["hex"], "20AC")
check("alpha not ascii", by["alpha"]["is_ascii"], False)
check("derive ascii boundary 127", tool.derive("x", 127)["is_ascii"], True)
check("derive boundary 128", tool.derive("x", 128)["is_ascii"], False)
check("derive hex padding", tool.derive("x", 65)["hex"], "0041")
check("entity_names fake-independent sorted", tool.entity_names(), sorted(html.entities.name2codepoint))

FAKE5 = {"amp;": "&", "amp": "&", "Aopf;": "\U0001d538", "NotEqualTilde;": "\u2242\u0338", "fjlig;": "fj"}
rows5 = tool.build_rows(html5_mapping=FAKE5, html5=True)
check("html5 rows sorted by name", [r["name"] for r in rows5], sorted(FAKE5))
by5 = {r["name"]: r for r in rows5}
check("html5 amp; row", by5["amp;"], {"name": "amp;", "codepoint": 38, "character": "&", "is_ascii": True, "hex": "0026"})
check("html5 amp (no semicolon) kept distinct", by5["amp"]["character"], "&")
check("html5 astral single char", by5["Aopf;"], {"name": "Aopf;", "codepoint": 120120, "character": "\U0001d538", "is_ascii": False, "hex": "1D538"})
check("html5 multi-char codepoint", by5["NotEqualTilde;"]["codepoint"], str(ord("\u2242")) + ";" + str(ord("\u0338")))
check("html5 multi-char hex", by5["NotEqualTilde;"]["hex"], "2242;0338")
check("html5 multi-char character", by5["NotEqualTilde;"]["character"], "\u2242\u0338")
check("html5 multi-char not ascii", by5["NotEqualTilde;"]["is_ascii"], False)
check("html5 ascii multi-char", by5["fjlig;"], {"name": "fjlig;", "codepoint": "102;106", "character": "fj", "is_ascii": True, "hex": "0066;006A"})
check("derive_html5 empty", tool.derive_html5("empty;", ""), {"name": "empty;", "codepoint": "", "character": "", "is_ascii": True, "hex": ""})

check("prefix a", [r["name"] for r in tool.build_rows(mapping=FAKE, prefix="a")], ["alpha", "amp"])
check("prefix A case-sensitive", [r["name"] for r in tool.build_rows(mapping=FAKE, prefix="A")], ["AElig"])
check("prefix html5", [r["name"] for r in tool.build_rows(html5_mapping=FAKE5, prefix="amp", html5=True)], ["amp", "amp;"])
check("prefix empty no filter", len(tool.build_rows(mapping=FAKE, prefix="")), len(FAKE))
check("prefix no match", tool.build_rows(mapping=FAKE, prefix="zzz"), [])
check("empty mapping", tool.build_rows(mapping={}), [])
check("empty html5 mapping", tool.build_rows(html5_mapping={}, html5=True), [])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["name", "codepoint", "character", "is_ascii", "hex"])
check("csv amp row", [r for r in parsed[1:] if r[0] == "amp"][0], ["amp", "38", "&", "true", "0026"])
check("csv copy row", [r for r in parsed[1:] if r[0] == "copy"][0], ["copy", "169", chr(169), "false", "00A9"])
check("csv row count", len(parsed) - 1, len(FAKE))
parsed5 = list(csv.reader(io.StringIO(tool.render_csv(rows5))))
check("csv html5 multi-char row", [r for r in parsed5[1:] if r[0] == "fjlig;"][0], ["fjlig;", "102;106", "fj", "true", "0066;006A"])

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(rows))
check("json top keys", sorted(payload.keys()), ["count", "entities"])
check("json keys", sorted(payload["entities"][0].keys()), ["character", "codepoint", "hex", "is_ascii", "name"])
check("json amp", [r for r in payload["entities"] if r["name"] == "amp"][0], {"character": "&", "codepoint": 38, "hex": "0026", "is_ascii": True, "name": "amp"})
check("json copy character", [r for r in payload["entities"] if r["name"] == "copy"][0]["character"], chr(169))
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(mapping=dict(reversed(list(FAKE.items()))))))
check("json html5 multi type", [r for r in json.loads(tool.render_json(rows5))["entities"] if r["name"] == "fjlig;"][0]["codepoint"], "102;106")
check("json empty", json.loads(tool.render_json([])), {"count": 0, "entities": []})
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["name", "codepoint", "character", "is_ascii", "hex"]])

# Real-environment checks, adaptive to the host interpreter tables.
real = tool.build_rows()
real_src = html.entities.name2codepoint
real_names = [r["name"] for r in real]
check("real names sorted", real_names, sorted(real_src))
check("real count matches name2codepoint", len(real), len(real_src))
check("real derivation consistent", all(r["codepoint"] == real_src[r["name"]] and r["character"] == chr(real_src[r["name"]]) and r["is_ascii"] == (real_src[r["name"]] < 128) and r["hex"] == format(real_src[r["name"]], "04X") for r in real), True)
check("real has ascii and non-ascii", (any(r["is_ascii"] for r in real), any(not r["is_ascii"] for r in real)), (True, True))
if "amp" in real_src:
    check("real amp", {x["name"]: x for x in real}["amp"], {"name": "amp", "codepoint": real_src["amp"], "character": chr(real_src["amp"]), "is_ascii": real_src["amp"] < 128, "hex": format(real_src["amp"], "04X")})

real5 = tool.build_rows(html5=True)
src5 = html.entities.html5
check("real html5 names sorted", [r["name"] for r in real5], sorted(src5))
check("real html5 count matches", len(real5), len(src5))
check("real html5 character matches", all(r["character"] == src5[r["name"]] for r in real5), True)
check("real html5 ascii consistent", all(r["is_ascii"] == all(ord(c) < 128 for c in r["character"]) for r in real5), True)
check("real html5 has multi-char", any(len(r["character"]) > 1 for r in real5), True)
check("real html5 superset-ish count >= default", len(real5) >= len(real), True)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "entities.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True, env=ENV)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["name", "codepoint", "character", "is_ascii", "hex"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))
    check("cli csv count matches real", len(cli_rows) - 1, len(real))

    json_out = os.path.join(tmp, "entities.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--prefix", "amp", "--output=" + json_out], capture_output=True, text=True, env=ENV)
    check("cli json+prefix exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["entities"]))
    check("cli json prefix only amp*", all(r["name"].startswith("amp") for r in data["entities"]), True)
    check("cli json sorted", [r["name"] for r in data["entities"]], sorted(r["name"] for r in data["entities"]))

    h5_out = os.path.join(tmp, "entities5.json")
    p = subprocess.run([sys.executable, TOOL, "--html5", "--format", "json", "--prefix", "amp", "--output", h5_out], capture_output=True, text=True, env=ENV)
    check("cli html5 exit 0", p.returncode, 0)
    with open(h5_out, encoding="utf-8") as fh:
        data5 = json.load(fh)
    expected5 = [n for n in sorted(src5) if n.startswith("amp")]
    check("cli html5 names", [r["name"] for r in data5["entities"]], expected5)
    check("cli html5 count >= default amp count", data5["count"] >= 1, True)

    p = subprocess.run([sys.executable, TOOL, "--prefix=lt"], capture_output=True, text=True, env=ENV)
    check("cli prefix= exit 0", p.returncode, 0)
    check("cli stdout lt present", "lt,60,<,true,003C" in p.stdout, True)

    p = subprocess.run([sys.executable, TOOL, "--html5=true", "--prefix", "fjlig"], capture_output=True, text=True, env=ENV)
    check("cli --html5=true exit 0", p.returncode, 0)
    check("cli --html5=true fjlig", "fj" in p.stdout, True)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
        (["--output"], "missing output value"),
        (["--format="], "empty format value"),
        (["--prefix="], "empty prefix value"),
        (["--html5=maybe"], "bad html5 value"),
        (["--html5", "true"], "html5 stray positional"),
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
