#!/usr/bin/env python3
"""Count CSV records. Stdlib only, offline.
Input is data only; nothing in it is executed.
First non-blank row is the header; later rows are records.
' a,b\n1,2\n3,4\n' -> header [a,b], total 2, columns 2, consistent True.
Empty text -> header [], total 0, columns 0, consistent True.
CSV out: index,fields  (fields joined by ';')
JSON: {header,rows:[{index,fields}],summary:{total,columns,blank,consistent},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
def count_records(text):
    rows=[r for r in csv.reader(io.StringIO(str(text))) if any(c.strip() for c in r)]
    header=rows[0] if rows else []
    data=rows[1:] if rows else []
    blank=sum(1 for r in rows if not any(c.strip() for c in r))
    cols=len(header) if header else max((len(r) for r in data),default=0)
    consistent=all(len(r)==cols for r in data) if data else True
    recs=[{"index":i+1,"fields":r} for i,r in enumerate(data)]
    return {"header":header,"rows":recs,"summary":{"total":len(recs),"columns":cols,"blank":blank,"consistent":consistent},"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["index","fields"])
    for r in result["rows"]: w.writerow([r["index"],";".join(r["fields"])])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count CSV records.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="count TEXT; repeatable, joined with newline, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text="\n".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    result=count_records(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
