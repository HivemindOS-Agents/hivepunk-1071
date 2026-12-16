#!/usr/bin/env python3
"""Parse byte-size values to bytes. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'1.5KiB' -> 1536 bytes. '2MB' -> 2000000 bytes.
Units (case-insensitive): B=1, KB/MB/GB/TB/PB are decimal
(1000^n), KIB/MIB/GIB/TIB/PIB are binary (1024^n).
Number is non-negative, digits both sides of '.' or ','.
CSV: input,normalized,bytes,status,error
JSON: {rows:[{index,input,normalized,bytes,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_MULT={"B":1,"KB":1000,"MB":1000**2,"GB":1000**3,"TB":1000**4,"PB":1000**5,"KIB":1024,"MIB":1024**2,"GIB":1024**3,"TIB":1024**4,"PIB":1024**5}
_RE=re.compile(r"^([0-9]+(?:[.,][0-9]+)?)\s*(B|KB|MB|GB|TB|PB|KIB|MIB|GIB|TIB|PIB)$")
def _num(d):
    return int(d) if d==d.to_integral_value() else float(d.normalize())
def _fmt(d):
    return format(d.normalize(),"f") if d!=d.to_integral_value() else str(int(d))
def parse_bytes(text):
    s=str(text).strip()
    m=_RE.match(s.upper())
    if not m:
        raise ValueError("invalid byte size: %r"%s)
    try:
        v=Decimal(m.group(1).replace(",","."))
    except InvalidOperation:
        raise ValueError("invalid byte size: %r"%s)
    total=v*_MULT[m.group(2)]
    return {"normalized":_fmt(total)+" B","bytes":_num(total)}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            row={"index":idx,"input":s,"ok":True,"error":""}; row.update(parse_bytes(s)); rows.append(row)
        except ValueError as exc:
            rows.append({"index":idx,"input":s,"normalized":"","bytes":None,"ok":False,"error":str(exc)})
    bad=sum(1 for r in rows if not r["ok"])
    return {"rows":rows,"summary":{"total":len(rows),"ok":len(rows)-bad,"bad":bad},"clean":bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith("#")])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","normalized","bytes","status","error"])
    for r in result["rows"]:
        w.writerow([r["input"],r["normalized"],"" if r["bytes"] is None else r["bytes"],"ok" if r["ok"] else "bad",r["error"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Parse byte-size values to bytes.")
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
