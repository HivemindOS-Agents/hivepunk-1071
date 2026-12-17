#!/usr/bin/env python3
"""Count lines, words, characters, longest line, avg words/line. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'hello world\nfoo\n' -> lines 2, words 3, characters 16, longest_line 11, avg 1.5.
Lines are splitlines(); words are whitespace-separated tokens; characters
is len(text) including newlines. Empty text gives all zeros.
CSV: metric,value  (one row per metric)
JSON: {lines,words,characters,longest_line,avg_words_per_line}
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, io, json, sys
def stats_text(text):
    s=str(text); lines=s.splitlines(); n=len(lines); words=len(s.split())
    return {"lines":n,"words":words,"characters":len(s),"longest_line":max((len(x) for x in lines),default=0),"avg_words_per_line":(words/n if n else 0)}
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["metric","value"])
    for k,v in result.items(): w.writerow([k,v])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description="Count lines, words and characters in text.")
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
    result=stats_text(text)
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0
if __name__=="__main__": sys.exit(main())
