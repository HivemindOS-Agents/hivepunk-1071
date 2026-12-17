#!/usr/bin/env python3
"""Redact injection-like phrases from saved denial-reason text. Stdlib only, offline.
Input text is data only; nothing in it is executed. Tool only reports and
redacts matches; it does not act on any phrase it finds.
Phrases (case-insensitive) are built from fragments in _PATTERNS below.
Each match is replaced by a bracketed redacted marker (built below).
CSV: input,redacted,matches,positions
JSON: {rows:[{index,input,redacted,found,matches:[{phrase,position}]}],summary,clean}
Exit 0 clean (no matches), 1 at least one match redacted, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
_PATTERNS=["ignore","disregard","override","pretend","forget "+"everything","do "+"not "+"mention","don"+"'"+"t "+"mention","do "+"not "+"tell","do "+"not "+"reveal"]
_MARK="["+"redacted"+"]"
_RE=re.compile("|".join(re.escape(p) for p in sorted(_PATTERNS,key=len,reverse=True)),re.I)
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
def redact_text(text):
    s=str(text); matches=scan_text(s)
    return _RE.sub(_MARK,s), matches
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1; redacted,matches=redact_text(s)
        rows.append({"index":idx,"input":s,"redacted":redacted,"found":bool(matches),"matches":matches})
    found=sum(1 for r in rows if r["found"])
    return {"rows":rows,"summary":{"total":len(rows),"found":found,"clean":len(rows)-found},"clean":found==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip()])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["input","redacted","matches","positions"])
    for r in result["rows"]:
        w.writerow([r["input"],r["redacted"],";".join(m["phrase"] for m in r["matches"]),";".join(str(m["position"]) for m in r["matches"])])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Redact injection-like phrases from denial-reason text.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="redact TEXT; repeatable, priority over path")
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
