#!/usr/bin/env python3
"""Deduplicate lines in text, preserving first appearance. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'a\nb\na\n\n\nb' -> output lines a,b,blank ; summary count_in 6 count_out 3 removed 3
Empty -> count_in 0 count_out 0 removed 0
CSV: index,first_line,line  (index = output position, first_line = 1-based source line)
JSON: {rows:[{index,line,first_line}],summary:{count_in,count_out,removed},clean}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
def unique_lines(text):
    lines=str(text).splitlines(); seen={}; rows=[]
    for i,line in enumerate(lines,1):
        if line not in seen:
            seen[line]=i; rows.append({"index":len(rows)+1,"line":line,"first_line":i})
    return {"rows":rows,"summary":{"count_in":len(lines),"count_out":len(rows),"removed":len(lines)-len(rows)},"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["index","first_line","line"])
    for r in result["rows"]: w.writerow([r["index"],r["first_line"],r["line"]])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Deduplicate lines, preserving first appearance.")
    p.add_argument("path",nargs="?",default="-",help="input file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="deduplicate TEXT; repeatable, joined with newline, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text="\n".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    result=unique_lines(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
