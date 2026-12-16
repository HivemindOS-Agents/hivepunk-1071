#!/usr/bin/env python3
"""Parse human byte sizes to bytes. Stdlib only, offline.

Units (case-insensitive): B=1; KB/MB/GB/TB/PB/EB = 1000^n;
KiB/MiB/GiB/TiB/PiB/EiB = 1024^n; single letters K/M/G/T/P/E
mean the decimal forms. Value is a non-negative Decimal with
digits on both sides of any '.' or ',' fraction. Optional
space between value and unit. Normalized form is canonical
value + canonical unit (KB, KiB, B, etc.).
CSV: input,normalized,bytes,unit,status,error
JSON: {rows:[{index,input,normalized,bytes,unit,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_MULT={"B":1}
for _i,_u in enumerate(["KB","MB","GB","TB","PB","EB"],1): _MULT[_u]=1000**_i
for _i,_u in enumerate(["KIB","MIB","GIB","TIB","PIB","EIB"],1): _MULT[_u]=1024**_i
for _d,_b in zip(["K","M","G","T","P","E"],["KB","MB","GB","TB","PB","EB"]): _MULT[_d]=_MULT[_b]
_CANON={"KIB":"KiB","MIB":"MiB","GIB":"GiB","TIB":"TiB","PIB":"PiB","EIB":"EiB","KB":"KB","MB":"MB","GB":"GB","TB":"TB","PB":"PB","EB":"EB","B":"B","K":"KB","M":"MB","G":"GB","T":"TB","P":"PB","E":"EB"}
_RE=re.compile(r"^([0-9]+(?:[.,][0-9]+)?)\s*([A-Za-z]+)$")
def _num(v):
    return int(v) if v==v.to_integral_value() else float(v)
def parse_size(text):
    s=str(text).strip()
    m=_RE.match(s)
    if not m: raise ValueError("invalid byte size: %r" % s)
    unit=m.group(2).upper()
    if unit not in _MULT: raise ValueError("unknown unit in byte size: %r" % s)
    try: val=Decimal(m.group(1).replace(",","."))
    except InvalidOperation: raise ValueError("invalid byte size: %r" % s)
    total=val*_MULT[unit]
    canon=_CANON[unit]
    norm_val=str(int(val)) if val==val.to_integral_value() else format(val.normalize(),"f")
    return {"normalized":"%s %s"%(norm_val,canon),"bytes":_num(total),"unit":canon}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            p=parse_size(s); row={"index":idx,"input":s,"ok":True,"error":""}; row.update(p); rows.append(row)
        except ValueError as exc:
            rows.append({"index":idx,"input":s,"normalized":"","bytes":None,"unit":"","ok":False,"error":str(exc)})
    bad=sum(1 for r in rows if not r["ok"])
    return {"rows":rows,"summary":{"total":len(rows),"ok":len(rows)-bad,"bad":bad},"clean":bad==0}
def process_lines(lines):
    kept=[]
    for raw in lines:
        s=str(raw).strip()
        if not s or s.startswith("#"): continue
        kept.append(s)
    return process(kept)
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","normalized","bytes","unit","status","error"])
    for r in result["rows"]:
        w.writerow([r["input"],r["normalized"],"" if r["bytes"] is None else str(r["bytes"]),r["unit"],"ok" if r["ok"] else "bad",r["error"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Parse human byte sizes to bytes.")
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
