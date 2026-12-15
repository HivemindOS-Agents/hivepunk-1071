#!/usr/bin/env python3
"""Convert hex colors to r,g,b,a and normalized hex. Stdlib only, offline.

Input sources (in priority order):
  - one or more --text TEXT arguments (repeatable), else
  - a text file path, or '-' / omitted for stdin,
    one value per non-blank, non-comment ('#') line.
Input order is preserved. Input text is data only;
nothing in it is executed. Note: file/stdin lines starting
with '#' would be comments, so use --text or a non-'#'
line form for '#' colors from files via --text; the raw
file line '#ff0000' is treated as a comment (see README).

Accepted forms (leading '#' required after stripping
surrounding whitespace):
  - #rgb       shorthand, each nibble doubled; alpha=255
  - #rrggbb    alpha=255
  - #rrggbbaa  alpha from the final byte
Normalized hex is lowercase '#rrggbb' (3/6-digit input) or
'#rrggbbaa' (8-digit input): the alpha form is kept exactly
when the input carried alpha.
Anything else is a bad row: missing '#', #rgba (4 digits),
1/2/5/7/>8 digits, non-hex characters, bare '#', or empty.
Text output is CSV: input,normalized,r,g,b,a,status,error
--json output: {"rows":[{index,input,normalized,r,g,b,a,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import csv
import io
import json
import re
import sys

_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")


def parse_hex_color(text):
    """Return dict with normalized,r,g,b,a,has_alpha. Raise ValueError."""
    s = str(text).strip()
    if not s:
        raise ValueError("empty hex color")
    if not s.startswith("#"):
        raise ValueError("hex color must start with '#': %r" % s)
    digits = s[1:]
    if not digits or not _HEX_RE.match(digits):
        raise ValueError("invalid hex color: %r" % s)
    n = len(digits)
    if n == 3:
        r, g, b = (int(ch * 2, 16) for ch in digits)
        a = 255
        normalized = "#%02x%02x%02x" % (r, g, b)
        has_alpha = False
    elif n == 6:
        r = int(digits[0:2], 16); g = int(digits[2:4], 16); b = int(digits[4:6], 16)
        a = 255
        normalized = "#" + digits.lower()
        has_alpha = False
    elif n == 8:
        r = int(digits[0:2], 16); g = int(digits[2:4], 16)
        b = int(digits[4:6], 16); a = int(digits[6:8], 16)
        normalized = "#" + digits.lower()
        has_alpha = True
    else:
        raise ValueError("hex color must have 3, 6 or 8 hex digits after '#': %r" % s)
    return {"normalized": normalized, "r": r, "g": g, "b": b, "a": a, "has_alpha": has_alpha}


def process(values):
    rows = []
    idx = 0
    for raw in values:
        s = str(raw).strip()
        # In file/stdin mode callers filter comment lines before
        # this; in --text mode a leading '#...' is a real color.
        # process() itself never skips '#': '#' handling is the
        # caller's job, so direct API rows starting with '#' count.
        if not s:
            continue
        idx += 1
        try:
            parsed = parse_hex_color(s)
            rows.append({"index": idx, "input": s, "normalized": parsed["normalized"],
                         "r": parsed["r"], "g": parsed["g"], "b": parsed["b"],
                         "a": parsed["a"], "ok": True, "error": ""})
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "normalized": "",
                         "r": None, "g": None, "b": None, "a": None,
                         "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def process_lines(lines):
    """File/stdin variant: skip blanks and '#' comment lines.

    Conflict: a hex color starts with '#', so file/stdin mode
    cannot distinguish '#ff0000' as a color from a comment.
    Documented rule: lines starting with '#' are comments and
    are skipped; use --text for '#' colors. Bare hex without
    '#' is a bad row (missing '#'), which makes the reason visible.
    """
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
    w.writerow(["input", "normalized", "r", "g", "b", "a", "status", "error"])
    for r in result["rows"]:
        def num(v):
            return "" if v is None else str(v)
        w.writerow([r["input"], r["normalized"], num(r["r"]), num(r["g"]), num(r["b"]), num(r["a"]),
                    "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Convert hex colors to r,g,b,a and normalized hex.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT",
                   help="convert TEXT (e.g. '#ff0000'); repeatable, order preserved; takes priority over path")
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
