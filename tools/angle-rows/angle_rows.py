#!/usr/bin/env python3
"""Parse angle values to degrees/radians. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'180deg' -> 180 degrees, pi radians. '1turn' -> 360 degrees.
Units (case-insensitive): deg=1 degree, rad=180/pi degrees,
grad=0.9 degrees, turn=360 degrees. Symbol forms: deg,
degree, degrees, rad, radian, radians, grad, gon, turn, rev,
circle also accepted. Optional leading sign.
CSV: input,normalized,degrees,radians,status,error
JSON: {rows:[{index,input,normalized,degrees,radians,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, math, re, sys
from decimal import Decimal, InvalidOperation
_FACTORS={"DEG":Decimal(1),"DEGREE":Decimal(1),"DEGREES":Decimal(1),"RAD":Decimal(str(180/math.pi)),"RADIAN":Decimal(str(180/math.pi)),"RADIANS":Decimal(str(180/math.pi)),"GRAD":Decimal("0.9"),"GON":Decimal("0.9"),"TURN":Decimal(360),"REV":Decimal(360),"CIRCLE":Decimal(360)}
_RE=re.compile(r"^([+-]?[0-9]+(?:[.,][0-9]+)?)\s*([A-Za-z]+)$")
def _num(d):
    f=float(d)
    return int(f) if f==int(f) else round(f,10)
def parse_angle(text):
    s=str(text).strip(); m=_RE.match(s)
    if not m or m.group(2).upper() not in _FACTORS:
        raise ValueError("invalid angle: %r"%s)
    try: v=Decimal(m.group(1).replace(",","."))
    except InvalidOperation: raise ValueError("invalid angle: %r"%s)
    deg=v*_FACTORS[m.group(2).upper()]
    return {"normalized":("%s deg"%_num(deg)),"degrees":_num(deg),"radians":round(float(deg)*math.pi/180,10)}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            row={"index":idx,"input":s,"ok":True,"error":""}; row.update(parse_angle(s)); rows.append(row)
        except ValueError as exc:
            rows.append({"index":idx,"input":s,"normalized":"","degrees":None,"radians":None,"ok":False,"error":str(exc)})
    bad=sum(1 for r in rows if not r["ok"])
    return {"rows":rows,"summary":{"total":len(rows),"ok":len(rows)-bad,"bad":bad},"clean":bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith("#")])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","normalized","degrees","radians","status","error"])
    for r in result["rows"]:
        w.writerow([r["input"],r["normalized"],"" if r["degrees"] is None else r["degrees"],"" if r["radians"] is None else r["radians"],"ok" if r["ok"] else "bad",r["error"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Parse angle values to degrees/radians.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="parse TEXT; repeatable, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: result=process(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
        result=process_lines(text.splitlines())
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1
if __name__=="__main__": sys.exit(main())
