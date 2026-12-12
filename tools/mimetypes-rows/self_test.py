#!/usr/bin/env python3
"""Self-test for mimetypes_rows.py. Run alone, no args, no network.

Uses temp dirs for CLI output files. Exits 0 only when all checks pass.
"""
import csv
import io
import json
import mimetypes
import os
import subprocess
import sys
import tempfile

import mimetypes_rows as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "mimetypes_rows.py")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


FAKE = {
    ".txt": "text/plain",
    ".html": "text/html",
    ".json": "application/json",
    ".js": "application/javascript",
    ".xml": "application/xml",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".zip": "application/zip",
    ".pdf": "application/pdf",
    ".mp3": "audio/mpeg",
    ".mp4": "video/mp4",
    ".bin": "application/octet-stream",
    ".hal": "application/hal+json",
    ".weird": "noslash",
    ".csv": "text/csv",
}
rows = tool.build_rows(mapping=FAKE)
check("rows sorted by extension", [r["extension"] for r in rows], sorted(FAKE))
by = {r["extension"]: r for r in rows}
check(".txt row", by[".txt"], {"extension": ".txt", "mime": "text/plain", "category": "text", "is_text": True})
check(".html is_text", by[".html"]["is_text"], True)
check(".csv is_text", by[".csv"]["is_text"], True)
check(".json row", by[".json"], {"extension": ".json", "mime": "application/json", "category": "application", "is_text": True})
check(".js is_text", by[".js"]["is_text"], True)
check(".xml is_text", by[".xml"]["is_text"], True)
check(".svg category/is_text", (by[".svg"]["category"], by[".svg"]["is_text"]), ("image", True))
check(".png not text", by[".png"]["is_text"], False)
check(".zip not text", by[".zip"]["is_text"], False)
check(".pdf not text", by[".pdf"]["is_text"], False)
check(".mp3 category", by[".mp3"]["category"], "audio")
check(".mp4 category", by[".mp4"]["category"], "video")
check(".bin row", by[".bin"], {"extension": ".bin", "mime": "application/octet-stream", "category": "application", "is_text": False})
check("+json suffix is_text", by[".hal"]["is_text"], True)
check("no-slash category is whole mime", by[".weird"]["category"], "noslash")
check("no-slash not text", by[".weird"]["is_text"], False)
check("derive uppercase text", tool.derive(".x", "Text/Plain")["is_text"], True)

check("prefix .t", [r["extension"] for r in tool.build_rows(mapping=FAKE, prefix=".t")], [".txt"])
check("prefix .j", [r["extension"] for r in tool.build_rows(mapping=FAKE, prefix=".j")], [".js", ".json"])
check("prefix empty no filter", len(tool.build_rows(mapping=FAKE, prefix="")), len(FAKE))
check("prefix no match", tool.build_rows(mapping=FAKE, prefix=".zzz"), [])
check("category text", [r["extension"] for r in tool.build_rows(mapping=FAKE, category="text")], [".csv", ".html", ".txt"])
check("category application", [r["extension"] for r in tool.build_rows(mapping=FAKE, category="application")], [".bin", ".hal", ".js", ".json", ".pdf", ".xml", ".zip"])
check("category case-insensitive", [r["extension"] for r in tool.build_rows(mapping=FAKE, category="TEXT")], [".csv", ".html", ".txt"])
check("category image (includes svg)", [r["extension"] for r in tool.build_rows(mapping=FAKE, category="image")], [".png", ".svg"])
check("prefix+category both", [r["extension"] for r in tool.build_rows(mapping=FAKE, prefix=".j", category="application")], [".js", ".json"])
check("prefix+category none", tool.build_rows(mapping=FAKE, prefix=".p", category="text"), [])

csv_text = tool.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["extension", "mime", "category", "is_text"])
check("csv .txt row", [r for r in parsed[1:] if r[0] == ".txt"][0], [".txt", "text/plain", "text", "true"])
check("csv .png row", [r for r in parsed[1:] if r[0] == ".png"][0], [".png", "image/png", "image", "false"])
check("csv .json row", [r for r in parsed[1:] if r[0] == ".json"][0], [".json", "application/json", "application", "true"])
check("csv row count", len(parsed) - 1, len(FAKE))

payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], len(FAKE))
check("json top keys", sorted(payload.keys()), ["count", "types"])
check("json keys", sorted(payload["types"][0].keys()), ["category", "extension", "is_text", "mime"])
check("json .txt", [r for r in payload["types"] if r["extension"] == ".txt"][0], {"category": "text", "extension": ".txt", "is_text": True, "mime": "text/plain"})
check("json deterministic", tool.render_json(rows), tool.render_json(tool.build_rows(mapping=dict(reversed(list(FAKE.items()))))))
check("json empty", json.loads(tool.render_json([])), {"count": 0, "types": []})
check("csv empty header only", list(csv.reader(io.StringIO(tool.render_csv([])))), [["extension", "mime", "category", "is_text"]])

# Real-environment checks, adaptive to the host interpreter table.
real = tool.build_rows()
real_exts = [r["extension"] for r in real]
check("real extensions sorted", real_exts, sorted(mimetypes.types_map))
check("real count matches types_map", len(real), len(mimetypes.types_map))
check("real mime matches types_map", all(r["mime"] == mimetypes.types_map[r["extension"]] for r in real), True)
check("real derivation consistent", all(r["category"] == r["mime"].split("/", 1)[0] and r["is_text"] == tool._is_text(r["mime"]) for r in real), True)
check("real has some text types", any(r["is_text"] for r in real), True)
check("real has some non-text types", any(not r["is_text"] for r in real), True)
if ".txt" in mimetypes.types_map:
    r = {x["extension"]: x for x in real}[".txt"]
    check("real .txt", (r["mime"], r["category"], r["is_text"]), (mimetypes.types_map[".txt"], "text", True))
if ".html" in mimetypes.types_map:
    check("real .html is_text", {x["extension"]: x for x in real}[".html"]["is_text"], True)

with tempfile.TemporaryDirectory() as tmp:
    csv_out = os.path.join(tmp, "mimes.csv")
    p = subprocess.run([sys.executable, TOOL, "--format", "csv", "--output", csv_out], capture_output=True, text=True)
    check("cli csv exit 0", p.returncode, 0)
    with open(csv_out, encoding="utf-8") as fh:
        cli_rows = list(csv.reader(io.StringIO(fh.read())))
    check("cli csv header", cli_rows[0], ["extension", "mime", "category", "is_text"])
    check("cli csv sorted", [r[0] for r in cli_rows[1:]], sorted(r[0] for r in cli_rows[1:]))

    json_out = os.path.join(tmp, "mimes.json")
    p = subprocess.run([sys.executable, TOOL, "--format=json", "--output=" + json_out], capture_output=True, text=True)
    check("cli json exit 0", p.returncode, 0)
    with open(json_out, encoding="utf-8") as fh:
        data = json.load(fh)
    check("cli json count matches", data["count"], len(data["types"]))
    check("cli json sorted", [m["extension"] for m in data["types"]], sorted(m["extension"] for m in data["types"]))
    check("cli json matches csv count", data["count"], len(cli_rows) - 1)

    p = subprocess.run([sys.executable, TOOL, "--prefix", ".t"], capture_output=True, text=True)
    check("cli prefix exit 0", p.returncode, 0)
    check("cli prefix only .t*", all(r.split(",")[0].startswith(".t") for r in p.stdout.strip().splitlines()[1:] if r), True)

    p = subprocess.run([sys.executable, TOOL, "--category", "text"], capture_output=True, text=True)
    check("cli category exit 0", p.returncode, 0)
    check("cli category only text", all(r.split(",")[2] == "text" for r in p.stdout.strip().splitlines()[1:] if r), True)

    p = subprocess.run([sys.executable, TOOL, "--prefix=.j", "--category=application"], capture_output=True, text=True)
    check("cli prefix+category exit 0", p.returncode, 0)
    lines = [r for r in p.stdout.strip().splitlines()[1:] if r]
    check("cli prefix+category values", all(r.split(",")[0].startswith(".j") and r.split(",")[2] == "application" for r in lines), True)

    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--prefix"], "missing prefix value"),
        (["--category"], "missing category value"),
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
