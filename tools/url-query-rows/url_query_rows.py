#!/usr/bin/env python3
"""Parse query strings / URLs into decoded key,value pairs. Stdlib only, offline.

Input sources (in priority order):
  - one or more --text TEXT arguments (repeatable), else
  - a text file path, or '-' / omitted for stdin,
    one input per non-blank, non-comment ('#') line.
Input order is preserved, and pairs within an input are
emitted in their original order (repeated keys kept).
Input text is data only; nothing in it is executed.

Parsing rules:
  - Fragment stripping: everything from the first '#'
    onward is discarded before decoding/validation, so
    'https://e.example/p?a=1#frag%zz' is clean.
  - If a '?' is present, the query is the text after the
    first '?'; otherwise the whole (fragment-stripped)
    input is treated as a bare query string, UNLESS it
    contains '://' (a scheme URL): a scheme URL with no
    '?' has no query and is a bad row.
  - Pairs are split on '&' only (';' is data, not a
    separator). Empty segments ('&&', trailing '&') are skipped.
  - 'key=value' splits on the first '='; a missing '='
    means an empty value ('flag' -> key='flag', value='').
    An empty key ('=v') is kept as key=''.
  - Percent-decoding with '+' as space, in keys and values
    alike (application/x-www-form-urlencoded semantics):
    '+' -> ' ', '%20' -> ' ', '%2B' -> '+', '%26' -> '&'.
  - Invalid percent escapes are bad rows: any '%' not
    followed by exactly two hex digits ('%zz', '%1', '%')
    in a key or value, or percent bytes that are not
    valid UTF-8 (e.g. '%FF'), make that whole input a
    single bad row (no partial pairs emitted for it).
  - An input yielding no pairs (e.g. 'https://e.example/p',
    '?', '?#frag') is a bad row: 'no query pairs found'.
Text output is CSV: input,key,value,status,error
--json output: {"rows":[{index,input,key,value,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
  where 'index' is the 1-based input number (repeated
  keys share it) and total/ok/bad count emitted rows.
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import csv
import io
import json
import re
import sys
import urllib.parse

_HEX2_RE = re.compile(r"[0-9a-fA-F]{2}")


def _decode_component(text, what):
    """Decode one key/value component; raise ValueError if invalid."""
    i = 0
    while True:
        i = text.find("%", i)
        if i < 0:
            break
        if not _HEX2_RE.match(text, i + 1) if i + 1 < len(text) else True:
            raise ValueError("invalid percent escape in %s: %r" % (what, text))
        i += 3
    try:
        return urllib.parse.unquote_plus(text, encoding="utf-8", errors="strict")
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("invalid UTF-8 from percent escapes in %s: %r (%s)" % (what, text, exc))


def extract_query(text):
    """Return the raw query substring: fragment stripped, after first '?' if any."""
    s = str(text).strip()
    s = s.split("#", 1)[0]
    if "?" in s:
        s = s.split("?", 1)[1]
    return s


def parse_query(text):
    """Return list of (key,value) decoded pairs for one input. Raise ValueError."""
    stripped = str(text).strip()
    no_fragment = stripped.split("#", 1)[0]
    if "://" in no_fragment and "?" not in no_fragment:
        raise ValueError("no query pairs found: %r" % stripped)
    query = extract_query(text)
    pairs = []
    for segment in query.split("&"):
        if segment == "":
            continue
        if "=" in segment:
            raw_key, raw_value = segment.split("=", 1)
        else:
            raw_key, raw_value = segment, ""
        key = _decode_component(raw_key, "key")
        value = _decode_component(raw_value, "value")
        pairs.append((key, value))
    if not pairs:
        raise ValueError("no query pairs found: %r" % str(text).strip())
    return pairs


def process(values):
    """Flatten inputs into pair rows; a bad input becomes one bad row."""
    rows = []
    idx = 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            pairs = parse_query(s)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "key": "", "value": "", "ok": False, "error": str(exc)})
            continue
        for key, value in pairs:
            rows.append({"index": idx, "input": s, "key": key, "value": value, "ok": True, "error": ""})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def process_lines(lines):
    """File/stdin variant: skip blanks and '#' comment lines."""
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if not s or s.startswith("#"):
            continue
        kept.append(s)
    return process(kept)


def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "key", "value", "status", "error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["key"], r["value"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse query strings / URLs into decoded key,value pairs.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT",
                   help="parse TEXT (query string or URL); repeatable, order preserved; takes priority over path")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.text:
        result = process(args.text)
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
        result = process_lines(text.splitlines())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
