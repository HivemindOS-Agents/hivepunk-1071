#!/usr/bin/env python3
"""Count ASCII consonants in text, case-insensitive. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Consonants are a-z excluding aeiou; y is a consonant. 'Abc y!' -> b:1,c:1,y:1
Empty/no consonants -> total 0 distinct 0 max None min None mean None
CSV: consonant,count (alphabetical)
JSON: {rows:[{index,consonant,count}],summary:{total_consonants,distinct,max_count,min_count,mean},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
from collections import Counter
VOWELS=set("aeiou")
def consonant_counts(text):
    c=Counter(ch.lower() for ch in str(text) if ch.isascii() and ch.isalpha() and ch.lower() not in VOWELS)
    rows=[{"index":i+1,"consonant":w,"count":n} for i,(w,n) in enumerate(sorted(c.items()))]
    vals=list(c.values())
    summary={"total_consonants":sum(vals),"distinct":len(c),"max_count":max(vals) if vals else None,"min_count":min(vals) if vals else None,"mean":(sum(vals)/len(vals)) if vals else None}
    return {"rows":rows,"summary":summary,"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["consonant","count"])
    for r in result["rows"]: w.writerow([r["consonant"],r["count"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count ASCII consonants in text.")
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
    result=consonant_counts(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
