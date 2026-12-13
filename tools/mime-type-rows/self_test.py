#!/usr/bin/env python3
"""Self-test for mime_rows.py. Run alone, no args, no network.

Fake-entry unit checks in-process, plus real known-type checks
and CLI checks (in temp dirs, both --flag value and --flag=value,
exit codes 0/2). Exits 0 only when every check passes.
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mime_rows

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "mime_rows.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


def cli(args, cwd):
    return subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=ENV, cwd=cwd)


# --- fake entries: sorting, category, is_text ---
fake = {
    ".TXT": "text/plain",
    "png": "image/png",
    ".json": "application/json",
    ".xml": "application/atom+xml",
    ".bin": "application/octet-stream",
    ".weird": "application/x-mystery",
    ".multi": ["text/b-types", "text/a-types"],
    ".noslash": "justaword",
}
rows = mime_rows.build_rows(fake)
by_ext = {}
for r in rows:
    by_ext.setdefault(r["extension"], []).append(r)
check("sorted by extension then type",
      [(r["extension"], r["type"]) for r in rows],
      sorted((r["extension"], r["type"]) for r in rows))
check("suffix order", [r["extension"] for r in rows],
      [".bin", ".json", ".multi", ".multi", ".noslash", ".png", ".txt", ".weird", ".xml"])
check("multi sorted by type", [r["type"] for r in by_ext[".multi"]], ["text/a-types", "text/b-types"])
check("extension normalised", ".txt" in by_ext and "txt" not in by_ext, True)
check("category text", by_ext[".txt"][0]["category"], "text")
check("category empty when no slash", by_ext[".noslash"][0]["category"], "")
check("is_text text/*", by_ext[".txt"][0]["is_text"], True)
check("is_text application/json", by_ext[".json"][0]["is_text"], True)
check("is_text +xml", by_ext[".xml"][0]["is_text"], True)
check("is_text image binary", by_ext[".png"][0]["is_text"], False)
check("is_text octet-stream binary", by_ext[".bin"][0]["is_text"], False)
check("is_text unknown application is None", by_ext[".weird"][0]["is_text"], None)
check("is_text no-slash is None", by_ext[".noslash"][0]["is_text"], None)

# --- fake entries: filters (AND) ---
check("filter prefix text/", [r["extension"] for r in mime_rows.filter_rows(rows, prefix="text/")], [".multi", ".multi", ".txt"])
check("filter prefix TEXT case-insensitive", len(mime_rows.filter_rows(rows, prefix="TEXT")), 3)
check("filter suffix .t", [r["extension"] for r in mime_rows.filter_rows(rows, suffix=".t")], [".txt"])
check("filter suffix without dot", [r["extension"] for r in mime_rows.filter_rows(rows, suffix="t")], [".txt"])
check("filter category application", [r["extension"] for r in mime_rows.filter_rows(rows, category="application")], [".bin", ".json", ".weird", ".xml"])
check("filter text-only", [r["extension"] for r in mime_rows.filter_rows(rows, text_only=True)], [".json", ".multi", ".multi", ".txt", ".xml"])
check("filter prefix+suffix AND empty", mime_rows.filter_rows(rows, prefix="image/", suffix=".txt"), [])
check("filter prefix+suffix AND hit", [r["type"] for r in mime_rows.filter_rows(rows, prefix="text/", suffix=".txt")], ["text/plain"])
check("filter no match", mime_rows.filter_rows(rows, prefix="zzz/"), [])

# --- rendering of fake rows ---
csv_text = mime_rows.render_csv(rows)
parsed = list(csv.reader(io.StringIO(csv_text)))
check("csv header", parsed[0], ["extension", "type", "category", "is_text"])
check("csv row count", len(parsed) - 1, len(rows))
check("csv header line exact", csv_text.splitlines()[0], "extension,type,category,is_text")
check("csv txt row", ".txt,text/plain,text,true" in csv_text.splitlines(), True)
check("csv unknown is_text empty", ".weird,application/x-mystery,application," in csv_text, True)
payload = json.loads(mime_rows.render_json(rows))
check("json count", payload["count"], len(rows))
check("json null for unknown is_text", payload["rows"][7]["is_text"], None)
check("json keys sorted", sorted(payload.keys()), ["count", "rows"])
check("csv==json rows", len(parsed) - 1, payload["count"])

# --- real known types ---
real = mime_rows.build_rows()
check("real rows non-empty", len(real) > 100, True)
check("real sorted", [(r["extension"], r["type"]) for r in real], sorted((r["extension"], r["type"]) for r in real))
real_by_ext = {}
for r in real:
    real_by_ext.setdefault(r["extension"], []).append(r)
check("real .txt is text/plain text", any(r["type"] == "text/plain" and r["is_text"] is True for r in real_by_ext.get(".txt", [])), True)
check("real .json is_text true", any(r["is_text"] is True for r in real_by_ext.get(".json", [])), True)
check("real .png is_text false", all(r["is_text"] is False for r in real_by_ext.get(".png", [])) and bool(real_by_ext.get(".png")), True)
check("real text-only all true", all(r["is_text"] is True for r in mime_rows.filter_rows(real, text_only=True)), True)

# --- guess_rows (real stdlib behaviour, shape only) ---
g = mime_rows.guess_rows("notes.txt")
check("guess .txt non-empty", len(g) >= 1, True)
check("guess .txt extension", [r["extension"] for r in g], [".txt"] * len(g))
check("guess .txt is text", all(r["is_text"] is True for r in g), True)
gu = mime_rows.guess_rows("archive.unknownext99")
check("guess unknown ext rows shaped", all(r["extension"] == ".unknownext99" for r in gu), True)

# --- CLI ---
with tempfile.TemporaryDirectory() as tmp:
    p = cli([], cwd=tmp)
    check("cli default csv exit 0", p.returncode, 0)
    check("cli default csv header", p.stdout.splitlines()[0], "extension,type,category,is_text")
    check("cli default csv has .txt row", any(line.startswith(".txt,") for line in p.stdout.splitlines()), True)
    p = cli(["--format", "json", "--prefix", "text/"], cwd=tmp)
    check("cli json+prefix exit 0", p.returncode, 0)
    data = json.loads(p.stdout)
    check("cli json prefix all text/", data["count"] > 0 and all(r["type"].startswith("text/") for r in data["rows"]), True)
    check("cli json count matches", data["count"], len(data["rows"]))
    p = cli(["--format=json", "--suffix=.txt"], cwd=tmp)
    data = json.loads(p.stdout)
    check("cli = form suffix", (p.returncode, data["count"] >= 1, all(r["extension"] == ".txt" for r in data["rows"])), (0, True, True))
    p = cli(["--text-only", "--category", "text"], cwd=tmp)
    lines = list(csv.reader(io.StringIO(p.stdout)))
    check("cli text-only+category", (p.returncode, all(r[3] == "true" and r[2] == "text" for r in lines[1:]) and len(lines) > 1), (0, True))
    p = cli(["--text-only=false", "--prefix", "image/"], cwd=tmp)
    check("cli text-only=false keeps images", (p.returncode, "image/" in p.stdout), (0, True))
    out = os.path.join(tmp, "out.csv")
    p = cli(["--prefix=image/", "--output", out], cwd=tmp)
    with open(out, encoding="utf-8") as fh:
        written = fh.read()
    check("cli --output file", (p.returncode, p.stdout, written.startswith("extension,type,category,is_text")), (0, "", True))
    p = cli(["--guess", "photo.png"], cwd=tmp)
    check("cli --guess png", (p.returncode, ".png" in p.stdout and "false" in p.stdout), (0, True))
    p = cli(["--guess=notes.txt", "--text-only"], cwd=tmp)
    check("cli --guess txt text-only", (p.returncode, ".txt" in p.stdout), (0, True))
    p = cli(["--prefix", "no-such-prefix/"], cwd=tmp)
    check("cli no matches still exit 0 header only", (p.returncode, p.stdout.strip().splitlines()), (0, ["extension,type,category,is_text"]))
    for args, label in [
        (["--format", "yaml"], "bad format"),
        (["--format="], "empty format"),
        (["--prefix"], "missing prefix value"),
        (["--output="], "empty output"),
        (["--text-only=maybe"], "bad text-only value"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
    ]:
        check("cli %s exit 2" % label, cli(args, cwd=tmp).returncode, 2)
    p = cli(["--output", os.path.join(tmp, "no-dir", "x.csv")], cwd=tmp)
    check("cli unwritable output exit 2", p.returncode, 2)

failures = [(n, g_, w) for n, g_, w in checks if g_ != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
