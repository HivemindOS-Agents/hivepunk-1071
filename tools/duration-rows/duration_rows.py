#!/usr/bin/env python3
"""Parse composite durations to seconds. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'1h30m' -> 5400 seconds, normalized '1h 30m'.
Units (case-insensitive): d=86400, h=3600, m=60, s=1, ms=0.001.
Value is a non-negative number, digits both sides of '.' or ','.
CSV: input,normalized,total_seconds,status,error
JSON: {rows:[{index,input,normalized,total_seconds,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_MULT={"D":Decimal(86400),"H":Decimal(3600),"M":Decimal(60),"S":Decimal(1),"MS":Decimal("0.001")}
_TOK=re.compile(r"\s*([0-9]+(?:[.,][0-9]+)?)\s*(ms|d|h|m|s)", re.I)
def _num(v):
    return int(v) if v==v.to_integral_value() else float(v.normalize())
def _norm(total):
    if total==0: return "0s"
    parts=[]; rem=total
    for unit,mult in [("d",86400),("h",3600),("m",60)]:
        n=int(rem//mult)
        if n: parts.append("%d%s"%(n,unit)); rem-=n*mult
    if rem!=0:
        s=format(rem.normalize(),"f") if rem!=rem.to_integral_value() else str(int(rem))
        parts.append("%ss"%s)
    return " ".join(parts)
def parse_duration(text):
    s=str(text).strip()
    if not s: raise ValueError("invalid duration: %r"%s)
    total=Decimal(0); pos=0; count=0
    while pos<len(s):
        m=_TOK.match(s,pos)
        if not m: raise ValueError("invalid duration: %r"%s)
        try: val=Decimal(m.group(1).replace(",","."))
        except InvalidOperation: raise ValueError("invalid duration: %r"%s)
        total+=val*_MULT[m.group(2).upper()]; pos=m.end(); count+=1
    if count==0: raise ValueError("invalid duration: %r"%s)
    return {"normalized":_norm(total),"total_seconds":_num(total)}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            p=parse_duration(s); row={"index":idx,"input":s,"ok":True,"error":""}; row.update(p); rows.append(row)
        except ValueError as exc:
            rows.append({"index":idx,"input":s,"normalized":"","total_seconds":None,"ok":False,"error":str(exc)})
    bad=sum(1 for r in rows if not r["ok"])
    return {"rows":rows,"summary":{"total":len(rows),"ok":len(rows)-bad,"bad":bad},"clean":bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith("#")])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","normalized","total_seconds","status","error"])
    for r in result["rows"]:
        w.writerow([r["input"],r["normalized"],"" if r["total_seconds"] is None else str(r["total_seconds"]),"ok" if r["ok"] else "bad",r["error"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Parse composite durations to seconds.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="parse TEXT; repeatable, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: result=process(args.text)
    else:
        try:
            text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
        result=process_lines(text.splitlines())
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1
if __name__=="__main__": sys.exit(main())
