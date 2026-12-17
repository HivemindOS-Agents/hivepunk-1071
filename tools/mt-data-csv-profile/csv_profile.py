#!/usr/bin/env python3
"""Profile CSV data: columns, types, missing, distinct. Stdlib only, offline.
Input is data only; nothing in it is executed.
Example: 'a,b\n1,\n2,x\n' -> row_count 2, a integer, b text (1 missing).
Types (from non-empty cells): all ints -> integer, else all numbers ->
number, else all true/false -> boolean, else text, none -> empty.
Duplicate headers, empty input and ragged rows raise ValueError.
CSV output: column,type,rows,missing,distinct
JSON: {row_count,column_count,columns:[{name,type,rows,missing,distinct}]}
Exit 0 ok, 2 usage/unreadable/profile error. --text may be one CSV blob.
"""
import argparse, csv, io, json, re, sys
_INT=re.compile(r"^[+-]?[0-9]+$")
def _is_number(s):
    try: float(s); return True
    except ValueError: return False
def _infer(vals):
    if not vals: return "empty"
    if all(_INT.match(v) for v in vals): return "integer"
    if all(_is_number(v) for v in vals): return "number"
    if all(v.lower() in ("true","false") for v in vals): return "boolean"
    return "text"
def profile_csv(text):
    if text is None: raise ValueError("empty csv")
    rows=list(csv.reader(io.StringIO(str(text))))
    rows=[r for r in rows if r]
    if not rows: raise ValueError("empty csv")
    rows=rows[:1]+[r for r in rows[1:] if len(r)!=1 or r[0].strip()]
    header=[h.strip() for h in rows[0]]
    if any(not h for h in header): raise ValueError("empty column name")
    if len(set(header))!=len(header): raise ValueError("duplicate column name")
    data=rows[1:]
    for i,r in enumerate(data,2):
        if len(r)!=len(header): raise ValueError("ragged row %d"%i)
    cols=[]
    for j,name in enumerate(header):
        cells=[r[j].strip() for r in data]
        vals=[c for c in cells if c!=""]
        cols.append({"name":name,"type":_infer(vals),"rows":len(data),"missing":len(cells)-len(vals),"distinct":len(set(vals))})
    return {"row_count":len(data),"column_count":len(header),"columns":cols}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["column","type","rows","missing","distinct"])
    for c in result["columns"]: w.writerow([c["name"],c["type"],c["rows"],c["missing"],c["distinct"]])
    return buf.getvalue()
def render_text(result):
    return "rows: %d\ncolumns: %d\n%s"%(result["row_count"],result["column_count"],render_csv(result))
def main(argv=None):
    p=argparse.ArgumentParser(description="Profile a CSV file: columns, types, missing, distinct.")
    p.add_argument("path",nargs="?",default="-",help="input CSV file, or '-' / omitted for stdin")
    p.add_argument("--text",action="append",default=None,metavar="TEXT",help="profile TEXT; repeatable, joined with newline, priority over path")
    p.add_argument("--json",action="store_true",help="emit JSON instead of CSV")
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: text="\n".join(args.text)
    else:
        try: text=sys.stdin.read() if args.path=="-" else open(args.path,encoding="utf-8").read()
        except (OSError,UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s"%(args.path,exc),file=sys.stderr); return 2
    try: result=profile_csv(text)
    except ValueError as exc:
        print("error: %s"%exc,file=sys.stderr); return 2
    if args.json: print(json.dumps(result,indent=2))
    else:
        # CLI header uses row_count (the JSON field name) instead of
        # render_csv's library header word; data rows are unchanged.
        out=render_csv(result).replace("column,type,rows,missing,distinct","column,type,row_count,missing,distinct",1)
        sys.stdout.write(out)
    return 0
if __name__=="__main__": sys.exit(main())
