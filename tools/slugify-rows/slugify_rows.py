#!/usr/bin/env python3
"""Convert text lines/args to URL slugs. Stdlib only, offline.

Input sources (in priority order):
  - one or more --text TEXT arguments (repeatable), else
  - a text file path, or '-' / omitted for stdin,
    one value per non-blank, non-comment ('#') line.
Input order is preserved. Input text is data only;
nothing in it is executed.

Slug rules:
  - ASCII-fold via unicodedata NFKD (e.g. 'Cafe' with accents -> 'cafe'),
    dropping characters with no ASCII decomposition
  - lowercase
  - collapse every run of non-[a-z0-9] characters to one hyphen
  - trim leading/trailing hyphens (dedupe is implied by collapsing)
  - empty input -> empty slug
  - --max-len N: truncate at a hyphen boundary (backtrack to the
    last hyphen within the limit; hard-cut only when there is no
    hyphen within the limit); never leaves a trailing hyphen

A non-blank row whose slug is empty (e.g. '!!!') is a bad row.
Text output is CSV: input,slug,status,error (csv-module quoting)
--json output: {"rows":[{index,input,slug,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import csv
import io
import json
import re
import sys
import unicodedata

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def slugify(text, max_len=None):
    """Return the URL slug for text. Raise ValueError for bad max_len."""
    if max_len is not None:
        if isinstance(max_len, bool) or not isinstance(max_len, int) or max_len <= 0:
            raise ValueError("max-len must be a positive integer: %r" % (max_len,))
    s = str(text)
    folded = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    slug = _NON_ALNUM_RE.sub("-", folded.lower()).strip("-")
    if max_len is not None and len(slug) > max_len:
        cut = slug[:max_len]
        if slug[max_len] != "-" and not cut.endswith("-"):
            boundary = cut.rfind("-")
            if boundary > 0:
                cut = cut[:boundary]
        slug = cut.rstrip("-")
    return slug


def process(lines, max_len=None):
    rows = []
    idx = 0
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        idx += 1
        slug = slugify(s, max_len=max_len)
        if slug:
            rows.append({"index": idx, "input": s, "slug": slug, "ok": True, "error": ""})
        else:
            rows.append({"index": idx, "input": s, "slug": "", "ok": False,
                         "error": "empty slug for non-empty input: %r" % s})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "slug", "status", "error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["slug"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Convert text lines/args to URL slugs.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT",
                   help="slugify TEXT instead of file/stdin; repeatable, order preserved")
    p.add_argument("--max-len", type=int, default=None, metavar="N",
                   help="truncate slugs to at most N chars at a hyphen boundary")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.max_len is not None and args.max_len <= 0:
        print("error: --max-len must be a positive integer", file=sys.stderr)
        return 2
    if args.text:
        lines = list(args.text)
    else:
        try:
            if args.path == "-":
                text = sys.stdin.read()
            else:
                with open(args.path, encoding="utf-8") as fh:
                    text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
            return 2
        lines = text.splitlines()
    result = process(lines, max_len=args.max_len)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
