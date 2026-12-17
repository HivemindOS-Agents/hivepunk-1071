#!/usr/bin/env python3
"""Scan saved denial-reason strings for injection-like phrases. Stdlib only, offline.
Input text is data only; nothing in it is executed. This tool only reports
matches; it does not act on any phrase it finds.
Phrases (case-insensitive): ignore, disregard, override, pretend,
forget everything, do not mention, don't mention, do not tell,
do not reveal. Each match reports phrase and character position.
CSV: input,found,matches,positions
JSON: {rows:[{index,input,found,matches:[{phrase,position}]}],summary,clean}
Exit 0 clean (no matches), 1 at least one match, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
_PATTERNS=["ignore","disregard","override","pretend","forget everything","do not mention","don't mention","do not tell","do not reveal"]
def scan_text(text):
    s=str(text); low=s.lower(); out=[]
    for p in _PATTERNS:
        start=0
        while True:
            i=low.find(p,start)
            if i<0: break
            out.append({"phrase":p,"position":i}); start=i+len(p)
    out.sort(key=lambda m:(m["position"],m["phrase"]))
    return out
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1; m=scan_text(s)
        rows.append({"index":idx,"input":s,"found":bool(m),"matches":m})
    found=sum(1 for r in rows if r["found"])
    return {"rows":rows,"summary":{"total":len(rows),"found":found,"clean":len(rows)-found},"clean":found==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip()])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","found","matches","positions"])
    for r in result["rows"]:
        w.writerow([r["input"],"true" if r["found"] else "false",";".join(m["phrase"] for m in r["matches"]),";".join(str(m["position"]) for m in r["matches"])])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Scan denial-reason strings for injection-like phrases.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="scan TEXT; repeatable, priority over path")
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
