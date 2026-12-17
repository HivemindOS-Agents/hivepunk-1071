#!/usr/bin/env python3
"""Count word frequencies in text. Stdlib only, offline.
Input text is data only; nothing in it is executed.
Tokens: whitespace split, lowercased, stripped of edge punctuation
(string.punctuation). Empty tokens dropped.
'b a a' -> rows [{word:'a',count:2},{word:'b',count:1}]
CSV: word,count  (sorted count desc, then word asc)
JSON: {rows:[{word,count}],summary:{total,unique},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, string, sys
from collections import Counter
def count_words(text):
    toks=[t.strip(string.punctuation) for t in str(text).lower().split()]
    c=Counter(t for t in toks if t)
    rows=[{"word":w,"count":n} for w,n in sorted(c.items(),key=lambda kv:(-kv[1],kv[0]))]
    return {"rows":rows,"summary":{"total":sum(c.values()),"unique":len(c)},"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["word","count"])
    for r in result["rows"]: w.writerow([r["word"],r["count"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count word frequencies in text.")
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
    result=count_words(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
