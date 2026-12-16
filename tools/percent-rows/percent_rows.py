#!/usr/bin/env python3
"""Parse percent / fraction values. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'45%' -> points 45, fraction 0.45, basis_points 4500.
'0.45' -> points 45, fraction 0.45, basis_points 4500.
Comma fraction allowed ('45,5%'); optional space before '%'.
CSV: input,normalized,percent_points,fraction,basis_points,status,error
JSON: {rows:[{index,input,normalized,percent_points,fraction,basis_points,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_RE = re.compile(r"^-?[0-9]+(?:[.,][0-9]+)?$")
def _num(d):
    return int(d) if d == d.to_integral_value() else float(d.normalize())
def _fmt(d):
    return format(d.normalize(), "f") if d != d.to_integral_value() else str(int(d))
def parse_percent(text):
    s = str(text).strip()
    is_pct = s.endswith("%")
    core = s[:-1].strip() if is_pct else s
    if not _RE.match(core):
        raise ValueError("invalid percent value: %r" % s)
    try:
        v = Decimal(core.replace(",", "."))
    except InvalidOperation:
        raise ValueError("invalid percent value: %r" % s)
    points, fraction = (v, v / 100) if is_pct else (v * 100, v)
    return {"normalized": _fmt(points) + "%", "percent_points": _num(points), "fraction": _num(fraction), "basis_points": int((fraction * 10000).to_integral_value(rounding="ROUND_HALF_UP"))}
def process(values):
    rows, idx = [], 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            row = {"index": idx, "input": s, "ok": True, "error": ""}
            row.update(parse_percent(s)); rows.append(row)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "normalized": "", "percent_points": None, "fraction": None, "basis_points": None, "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith("#")])
def render_csv(result):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "normalized", "percent_points", "fraction", "basis_points", "status", "error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["normalized"], "" if r["percent_points"] is None else r["percent_points"], "" if r["fraction"] is None else r["fraction"], "" if r["basis_points"] is None else r["basis_points"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()
def main(argv=None):
    p = argparse.ArgumentParser(description="Parse percent values.")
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
