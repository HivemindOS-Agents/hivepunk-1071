#!/usr/bin/env python3
"""Parse hex colours to normalized form and RGB/luminance. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Accepts optional '#', 3 or 6 hex digits, case-insensitive. A bare token
without '#' must contain at least one digit, so plain words made only of
letters a-f (e.g. 'bad', 'abc') are bad rows, not colours; '#bad' is a
colour because the '#' disambiguates it.
Normalized: '#' + 6 uppercase digits (3-digit expanded).
CSV: input,normalized,r,g,b,luminance,status,error
JSON: {rows:[{index,input,normalized,r,g,b,luminance,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
_RE = re.compile(r"^#?([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")
def parse_color(text):
    s = str(text).strip()
    m = _RE.match(s)
    if not m:
        raise ValueError("invalid hex colour: %r" % s)
    if not s.startswith("#") and not any(c.isdigit() for c in m.group(1)):
        raise ValueError("invalid hex colour: %r" % s)
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    lum = round(0.2126 * r + 0.7152 * g + 0.0722 * b, 6)
    return {"normalized": "#" + h.upper(), "r": r, "g": g, "b": b, "luminance": lum}
def process(values):
    rows, idx = [], 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            p = parse_color(s)
            row = {"index": idx, "input": s, "ok": True, "error": ""}
            row.update(p); rows.append(row)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "normalized": "", "r": None, "g": None, "b": None, "luminance": None, "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}
def process_lines(lines):
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if not s:
            continue
        # Comment only when '#' is followed by space/tab or is bare '#';
        # '#f00' / '#123' are colours and must be kept.
        if s == "#" or s.startswith("# ") or s.startswith("#\t"):
            continue
        kept.append(s)
    return process(kept)
def render_csv(result):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "normalized", "r", "g", "b", "luminance", "status", "error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["normalized"], "" if r["r"] is None else r["r"], "" if r["g"] is None else r["g"], "" if r["b"] is None else r["b"], "" if r["luminance"] is None else r["luminance"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()
def main(argv=None):
    p = argparse.ArgumentParser(description="Parse hex colours.")
    p.add_argument("path", nargs="?", default="-")
    p.add_argument("--text", action="append", default=None, metavar="TEXT")
    p.add_argument("--json", action="store_true")
    try:
        args = p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.text:
        result = process(args.text)
    else:
        try:
            text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr); return 2
        result = process_lines(text.splitlines())
    print(json.dumps(result, indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1
if __name__ == "__main__":
    sys.exit(main())
