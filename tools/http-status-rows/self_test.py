#!/usr/bin/env python3
"""Self-test for http_status_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

import http_status_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "http_status_rows.py")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {404: "Not Found", 200: "OK", 100: "Continue", 301: "Moved Permanently", 500: "Internal Server Error", 418: "I'm a teapot"}
rows = tool.build_rows(mapping=FAKE)
check("rows sorted numerically", [r["code"] for r in rows], [100, 200, 301, 404, 418, 500])
by = {r["code"]: r for r in rows}
check("100 row", by[100], {"code": 100, "name": "Continue", "category": "1xx", "is_error": False})
check("200 row", by[200], {"code": 200, "name": "OK", "category": "2xx", "is_error": False})
check("301 category", by[301]["category"], "3xx")
check("301 not error", by[301]["is_error"], False)
check("404 row", by[404], {"code": 404, "name": "Not Found", "category": "4xx", "is_error": True})
check("418 is_error", by[418]["is_error"], True)
check("500 category/is_error", (by[500]["category"], by[500]["is_error"]), ("5xx", True))
check("unknown category below 100", tool.derive(99, "Fake")["category"], "unknown")
check("unknown not error below 100", tool.derive(99, "Fake")["is_error"], False)
check("unknown category above 599", tool.derive(600, "Fake")["category"], "unknown")
check("600 not is_error", tool.derive(600, "Fake")["is_error"], False)

check("prefix 4", [r["code"] for r in tool.build_rows(mapping=FAKE, prefix="4")], [404, 418])
check("prefix 41", [r["code"] for r in tool.build_rows(mapping=FAKE, prefix="41")], [418])
check("prefix empty no filter", [r["code"] for r in tool.build_rows(mapping=FAKE, prefix="")], [100, 200, 301, 404, 418, 500])
check("min_code 400", [r["code"] for r in tool.build_rows(mapping=FAKE, min_code=400)], [404, 418, 500])
check("min_code 404 inclusive", [r["code"] for r in tool.build_rows(mapping=FAKE, min_code=404)], [404, 418, 500])
check("min_code none", tool.build_rows(mapping=FAKE, min_code=999), [])
check("prefix+min_code", [r["code"] for r in tool.build_rows(mapping=FAKE, prefix="4", min_code=418)], [418])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["code", "name", "category", "is_error"])
check("csv 200 row", [r for r in parsed[1:] if r[0] == "200"][0], ["200", "OK", "2xx", "false"])
check("csv 404 row", [r for r in parsed[1:] if r[0] == "404"][0], ["404", "Not Found", "4xx", "true"])
check("csv 500 row", [r for r in parsed[1:] if r[0] == "500"][0], ["500", "Internal Server Error", "5xx", "true"])
check("csv row count", len(parsed) - 1, len(FAKE))

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(FAKE))
check("json top keys", sorted(payload.keys()), ["count", "statuses"])
check("json keys", sorted(payload["statuses"][0].keys()), ["category", "code", "is_error", "name"])
check("json 200", payload["statuses"][1], {"category": "2xx", "code": 200, "is_error": False, "name": "OK"})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(mapping=dict(reversed(list(FAKE.items()))))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "statuses": []})
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["code", "name", "category", "is_error"]])

# Real-environment checks, adaptive to the host http.client table.
real = tool.build_rows()
real_codes = [r["code"] for r in real]
check("real codes sorted", real_codes, sorted(real_codes))
check("real codes unique", len(set(real_codes)) == len(real_codes), True)
check("real non-empty", len(real_codes) > 0, True)
check("real derivation consistent", all(r["category"] == ("%dxx" % (r["code"] // 100) if 100 <= r["code"] <= 599 else "unknown") and r["is_error"] == (400 <= r["code"] <= 599) for r in real), True)
if 200 in real_codes:
    r = {x["code"]: x for x in real}[200]
    check("real 200", (r["name"], r["category"], r["is_error"]), ("OK", "2xx", False))
if 404 in real_codes:
    r = {x["code"]: x for x in real}[404]
    check("real 404", (r["name"], r["category"], r["is_error"]), ("Not Found", "4xx", True))

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "status.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["code", "name", "category", "is_error"])
    check("cli csv sorted", [int(r[0]) for r in cli_rows[1:]], sorted(int(r[0]) for r in cli_rows[1:]))

    json_out = os.path.join(tmp, "status.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--output=" + json_out], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["statuses"]))
    check("cli json sorted", [m["code"] for m in data["statuses"]], sorted(m["code"] for m in data["statuses"]))
    check("cli json matches csv count", data["count"], len(cli_rows) - 1)

    p = subprocess.run([sys.executable, TOOL, "--prefix", "5"], capture_output=True, text=True)
    check("cli prefix exit 0", p.returncode, 0)
    check("cli prefix only 5xx codes", all(r.split(",")[0].startswith("5") for r in p.stdout.strip().splitlines()[1:]), True)

    p = subprocess.run([sys.executable, TOOL, "--min-code", "400"], capture_output=True, text=True)
    check("cli min-code exit 0", p.returncode, 0)
    check("cli min-code all >=400", all(int(r.split(",")[0]) >= 400 for r in p.stdout.strip().splitlines()[1:]), True)

    p = subprocess.run([sys.executable, TOOL, "--prefix=4", "--min-code=418"], capture_output=True, text=True)
    check("cli prefix+min-code exit 0", p.returncode, 0)
    check("cli prefix+min-code values", all(r.split(",")[0].startswith("4") and int(r.split(",")[0]) >= 418 for r in p.stdout.strip().splitlines()[1:]), True)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--min-code", "abc"], "bad min-code"),
        (["--min-code"], "missing min-code value"),
        (["--prefix", "x"], "non-numeric prefix"),
        (["--prefix"], "missing prefix value"),
        (["--format"], "missing format value"),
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
