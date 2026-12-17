#!/usr/bin/env python3
"""Summarise integer tokens in text. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Tokens: whitespace split; a token is an integer only if int(token) succeeds.
'3 1 2' -> rows cumulative 3,4,6; summary count 3 total 6 min 1 max 3 mean 2.0
Empty/no integers -> count 0 total 0 min None max None mean None
CSV: index,value,cumulative
JSON: {rows:[{index,value,cumulative}],summary:{count,total,min,max,mean},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
def sum_ints(text):
    vals=[]
    for tok in str(text).split():
        try: vals.append(int(tok))
        except ValueError: pass
    rows=[]; run=0
    for i,v in enumerate(vals,1):
        run+=v; rows.append({"index":i,"value":v,"cumulative":run})
    summary={"count":len(vals),"total":run,"min":min(vals) if vals else None,"max":max(vals) if vals else None,"mean":(run/len(vals)) if vals else None}
    return {"rows":rows,"summary":summary,"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["index","value","cumulative"])
    for r in result["rows"]: w.writerow([r["index"],r["value"],r["cumulative"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Summarise integer tokens in text.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="summarise TEXT; repeatable, joined with space, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text=" ".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    result=sum_ints(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
