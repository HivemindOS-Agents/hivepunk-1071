#!/usr/bin/env python3
"""Parse temperatures to Celsius/Fahrenheit/Kelvin. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'100C' -> 100 C, 212 F, 373.15 K. '32F' -> 0 C.
Units (case-insensitive): C/CELSIUS, F/FAHRENHEIT, K/KELVIN.
Number is signed, digits both sides of '.' or ','.
CSV: input,normalized,celsius,fahrenheit,kelvin,status,error
JSON: {rows:[{index,input,normalized,celsius,fahrenheit,kelvin,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_FACTORS={"C":(Decimal(1),Decimal(0)),"CELSIUS":(Decimal(1),Decimal(0)),"F":(Decimal(5)/Decimal(9),Decimal(32)),"FAHRENHEIT":(Decimal(5)/Decimal(9),Decimal(32)),"K":(Decimal(1),Decimal("273.15"))}
_RE=re.compile(r"^([+-]?[0-9]+(?:[.,][0-9]+)?)\s*([A-Za-z]+)$")
def _num(d):
    if d==d.to_integral_value(): return int(d)
    return float(d.normalize())
def _round(d): return _num(Decimal(str(round(float(d),10))))
def parse_temperature(text):
    s=str(text).strip(); m=_RE.match(s)
    if not m or m.group(2).upper() not in _FACTORS:
        raise ValueError("invalid temperature: %r"%s)
    try: v=Decimal(m.group(1).replace(",","."))
    except InvalidOperation: raise ValueError("invalid temperature: %r"%s)
    if m.group(2).upper() in ("K","KELVIN") and v<0:
        raise ValueError("invalid temperature: %r"%s)
    scale,offset=_FACTORS[m.group(2).upper()]
    celsius=(v-offset)*scale if m.group(2).upper() in ("F","FAHRENHEIT") else (v if m.group(2).upper() in ("C","CELSIUS") else v-Decimal("273.15"))
    if celsius<Decimal("-273.15"): raise ValueError("invalid temperature: %r"%s)
    f=celsius*Decimal(9)/Decimal(5)+Decimal(32); k=celsius+Decimal("273.15")
    return {"normalized":"%s C"%_round(celsius),"celsius":_round(celsius),"fahrenheit":_round(f),"kelvin":_round(k)}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            row={"index":idx,"input":s,"ok":True,"error":""}; row.update(parse_temperature(s)); rows.append(row)
        except ValueError as exc:
            rows.append({"index":idx,"input":s,"normalized":"","celsius":None,"fahrenheit":None,"kelvin":None,"ok":False,"error":str(exc)})
    bad=sum(1 for r in rows if not r["ok"])
    return {"rows":rows,"summary":{"total":len(rows),"ok":len(rows)-bad,"bad":bad},"clean":bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith("#")])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","normalized","celsius","fahrenheit","kelvin","status","error"])
    for r in result["rows"]:
        vals=["" if r[k] is None else r[k] for k in ("celsius","fahrenheit","kelvin")]
        w.writerow([r["input"],r["normalized"]]+vals+["ok" if r["ok"] else "bad",r["error"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Parse temperatures to Celsius/Fahrenheit/Kelvin.")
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
