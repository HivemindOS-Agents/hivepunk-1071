#!/usr/bin/env python3
"""Count vowels aeiou in text, case-insensitive. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Non-vowel characters are ignored. 'Aea!' -> rows a:2,e:1; summary total 3 distinct 2 max 2 min 1 mean 1.5
Empty/no vowels -> total 0 distinct 0 max None min None mean None
CSV: vowel,count  (alphabetical)
JSON: {rows:[{index,vowel,count}],summary:{total_vowels,distinct,max_count,min_count,mean},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
from collections import Counter
VOWELS=set("aeiou")
def vowel_counts(text):
    c=Counter(ch.lower() for ch in str(text) if ch.lower() in VOWELS and ch.isascii())
    rows=[{"index":i+1,"vowel":w,"count":n} for i,(w,n) in enumerate(sorted(c.items()))]
    vals=list(c.values())
    summary={"total_vowels":sum(vals),"distinct":len(c),"max_count":max(vals) if vals else None,"min_count":min(vals) if vals else None,"mean":(sum(vals)/len(vals)) if vals else None}
    return {"rows":rows,"summary":summary,"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["vowel","count"])
    for r in result["rows"]: w.writerow([r["vowel"],r["count"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count vowels aeiou in text.")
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
    result=vowel_counts(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
