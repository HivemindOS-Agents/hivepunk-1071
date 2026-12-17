#!/usr/bin/env python3
"""Parse file sizes to bytes, kilobytes, megabytes. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'1KB' -> 1000 bytes. '1KiB' -> 1024 bytes. '1.5MB' -> 1500000 bytes.
Units (case-insensitive): B/BYTE(S)=1, KB/KILOBYTE(S)=1000,
MB/MEGABYTE(S)=1000**2, GB/GIGABYTE(S)=1000**3, TB/TERABYTE(S)=1000**4,
PB/PETABYTE(S)=1000**5, KIB=1024, MIB=1024**2, GIB=1024**3, TIB=1024**4,
PIB=1024**5. Number is non-negative, digits both sides of '.' or ','.
CSV: input,normalized,bytes,kb,mb,status,error
JSON: {rows:[{index,input,normalized,bytes,kb,mb,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_FACTORS={}
def _add(names,f):
    for n in names: _FACTORS[n]=Decimal(f)
_add(['B','BYTE','BYTES'],1)
_add(['KB','KILOBYTE','KILOBYTES'],1000)
_add(['MB','MEGABYTE','MEGABYTES'],1000**2)
_add(['GB','GIGABYTE','GIGABYTES'],1000**3)
_add(['TB','TERABYTE','TERABYTES'],1000**4)
_add(['PB','PETABYTE','PETABYTES'],1000**5)
_add(['KIB'],1024); _add(['MIB'],1024**2); _add(['GIB'],1024**3); _add(['TIB'],1024**4); _add(['PIB'],1024**5)
_RE=re.compile(r'^([0-9]+(?:[.,][0-9]+)?)\s*([A-Za-z]+)$')
def _num(d):
    q=Decimal(d).quantize(Decimal('0.0000000001'))
    return int(q) if q==int(q) else float(q)
def parse_size(text):
    s=str(text).strip(); m=_RE.match(s)
    if not m or m.group(2).upper() not in _FACTORS:
        raise ValueError('invalid size: %r'%s)
    try: v=Decimal(m.group(1).replace(',','.'))
    except InvalidOperation: raise ValueError('invalid size: %r'%s)
    b=v*_FACTORS[m.group(2).upper()]
    return {'normalized':'%s B'%_num(b),'bytes':_num(b),'kb':_num(b/Decimal(1000)),'mb':_num(b/Decimal(1000000))}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            row={'index':idx,'input':s,'ok':True,'error':''}; row.update(parse_size(s)); rows.append(row)
        except ValueError as exc:
            rows.append({'index':idx,'input':s,'normalized':'','bytes':None,'kb':None,'mb':None,'ok':False,'error':str(exc)})
    bad=sum(1 for r in rows if not r['ok'])
    return {'rows':rows,'summary':{'total':len(rows),'ok':len(rows)-bad,'bad':bad},'clean':bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith('#')])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator='\n')
    w.writerow(['input','normalized','bytes','kb','mb','status','error'])
    for r in result['rows']:
        w.writerow([r['input'],r['normalized'],'' if r['bytes'] is None else r['bytes'],'' if r['kb'] is None else r['kb'],'' if r['mb'] is None else r['mb'],'ok' if r['ok'] else 'bad',r['error']])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description='Parse file sizes to bytes.')
    p.add_argument('path',nargs='?',default='-',help="input file, or '-' / omitted for stdin")
    p.add_argument('--text',action='append',default=None,metavar='TEXT',help='parse TEXT; repeatable, priority over path')
    p.add_argument('--json',action='store_true',help='emit JSON instead of CSV')
    try: args=p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc: return 0 if exc.code==0 else 2
    if args.text: result=process(args.text)
    else:
        try: text=sys.stdin.read() if args.path=='-' else open(args.path,encoding='utf-8').read()
        except (OSError,UnicodeDecodeError) as exc:
            print('error: cannot read %s: %s'%(args.path,exc),file=sys.stderr); return 2
        result=process_lines(text.splitlines())
    print(json.dumps(result,indent=2)) if args.json else sys.stdout.write(render_csv(result))
    return 0 if result['clean'] else 1
if __name__=='__main__': sys.exit(main())
