#!/usr/bin/env python3
"""Count a-z letters in text, case-insensitive. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Non a-z characters are ignored. 'Aab!' -> rows a:2,b:1; summary total 3 distinct 2 max 2 min 1 mean 1.5
Empty/no letters -> total 0 distinct 0 max None min None mean None
CSV: letter,count  (alphabetical)
JSON: {rows:[{index,letter,count}],summary:{total_letters,distinct,max_count,min_count,mean},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
from collections import Counter
def letter_counts(text):
    c=Counter(ch.lower() for ch in str(text) if 'a' <= ch.lower() <= 'z' and ch.isascii())
    rows=[{"index":i+1,"letter":w,"count":n} for i,(w,n) in enumerate(sorted(c.items()))]
    vals=list(c.values())
    summary={"total_letters":sum(vals),"distinct":len(c),"max_count":max(vals) if vals else None,"min_count":min(vals) if vals else None,"mean":(sum(vals)/len(vals)) if vals else None}
    return {"rows":rows,"summary":summary,"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["letter","count"])
    for r in result["rows"]: w.writerow([r["letter"],r["count"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count a-z letters in text.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="count TEXT; repeatable, joined with space, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text=" ".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    result=letter_counts(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
