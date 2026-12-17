#!/usr/bin/env python3
"""Summarise line lengths in text. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'aa\nb\nccc' -> rows lengths 2,1,3; summary count 3 total 6 min 1 max 3 mean 2.0 blank 0
Empty text -> count 0 total 0 min None max None mean None blank 0
Length counts characters in the line without its newline.
CSV: index,length
JSON: {rows:[{index,length}],summary:{count,total,min,max,mean,blank},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
def line_lengths(text):
    lines=str(text).splitlines()
    rows=[{"index":i+1,"length":len(line)} for i,line in enumerate(lines)]
    lens=[r["length"] for r in rows]
    summary={"count":len(lens),"total":sum(lens),"min":min(lens) if lens else None,"max":max(lens) if lens else None,"mean":(sum(lens)/len(lens)) if lens else None,"blank":sum(1 for x in lens if x==0)}
    return {"rows":rows,"summary":summary,"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["index","length"])
    for r in result["rows"]: w.writerow([r["index"],r["length"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Summarise line lengths in text.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="summarise TEXT; repeatable, joined with newline, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text="\n".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    result=line_lengths(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
