#!/usr/bin/env python3
"""Summarise a JSON document. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'[{"a":1},{"b":2}]' -> type array, count 2, keys [a,b]
'{"b":1,"a":2}' -> type object, count 2, keys [a,b]
'42' -> type scalar, count 1, keys []
Keys: for arrays, sorted union of object keys; for objects, sorted keys.
CSV: metric,value  (type,count,keys with keys joined by ';')
JSON: {type,count,keys,summary:{type,count,key_count},clean}
Exit 0 ok, 2 usage/unreadable/invalid JSON.
"""
import argparse, csv, io, json, sys
def summarize_json(text):
    data=json.loads(str(text))
    if isinstance(data,list):
        keys=sorted({k for item in data if isinstance(item,dict) for k in item})
        kind="array"; count=len(data)
    elif isinstance(data,dict):
        keys=sorted(data); kind="object"; count=len(data)
    else:
        keys=[]; kind="scalar"; count=1
    return {"type":kind,"count":count,"keys":keys,"summary":{"type":kind,"count":count,"key_count":len(keys)},"clean":True}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["metric","value"])
    w.writerow(["type",result["type"]]); w.writerow(["count",result["count"]]); w.writerow(["keys",";".join(result["keys"])])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Summarise a JSON document.")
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
    try: result=summarize_json(text)
    except (ValueError,TypeError) as exc:
        print("error: invalid JSON: %s"%exc,file=sys.stderr); return 2
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
