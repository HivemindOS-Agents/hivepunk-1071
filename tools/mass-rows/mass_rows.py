#!/usr/bin/env python3
"""Parse masses to kilograms, grams, pounds. Stdlib only, offline.
Input text is data only; nothing in it is executed.
'1kg' -> 1 kg, 1000 g. '2lb' -> 0.90718474 kg.
Units (case-insensitive): KG/KILOGRAM(S)=1, G/GRAM(S)=0.001,
MG/MILLIGRAM(S)=0.000001, LB/LBS/POUND(S)=0.45359237,
OZ/OUNCE(S)=0.028349523125, T/TONNE/TONNES/T=1000
(factors to kg; 1 t = 1000 kg). Number is non-negative,
digits both sides of '.' or ','.
CSV: input,normalized,kg,g,lb,status,error
JSON: {rows:[{index,input,normalized,kg,g,lb,ok,error}],summary,clean}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse, csv, io, json, re, sys
from decimal import Decimal, InvalidOperation
_FACTORS={'KG':Decimal(1),'KILOGRAM':Decimal(1),'KILOGRAMS':Decimal(1),'G':Decimal('0.001'),'GRAM':Decimal('0.001'),'GRAMS':Decimal('0.001'),'MG':Decimal('0.000001'),'MILLIGRAM':Decimal('0.000001'),'MILLIGRAMS':Decimal('0.000001'),'LB':Decimal('0.45359237'),'LBS':Decimal('0.45359237'),'POUND':Decimal('0.45359237'),'POUNDS':Decimal('0.45359237'),'OZ':Decimal('0.028349523125'),'OUNCE':Decimal('0.028349523125'),'OUNCES':Decimal('0.028349523125'),'T':Decimal(1000),'TONNE':Decimal(1000),'TONNES':Decimal(1000)}
_RE=re.compile(r'^([0-9]+(?:[.,][0-9]+)?)\s*([A-Za-z]+)$')
def _num(d):
    q=Decimal(d).quantize(Decimal('0.0000000001'))
    return int(q) if q==int(q) else float(q)
def parse_mass(text):
    s=str(text).strip(); m=_RE.match(s)
    if not m or m.group(2).upper() not in _FACTORS:
        raise ValueError('invalid mass: %r'%s)
    try: v=Decimal(m.group(1).replace(',','.'))
    except InvalidOperation: raise ValueError('invalid mass: %r'%s)
    kg=v*_FACTORS[m.group(2).upper()]
    return {'normalized':'%s kg'%_num(kg),'kg':_num(kg),'g':_num(kg*Decimal(1000)),'lb':_num(kg/Decimal('0.45359237'))}
def process(values):
    rows=[]; idx=0
    for raw in values:
        s=str(raw).strip()
        if not s: continue
        idx+=1
        try:
            row={'index':idx,'input':s,'ok':True,'error':''}; row.update(parse_mass(s)); rows.append(row)
        except ValueError as exc:
            rows.append({'index':idx,'input':s,'normalized':'','kg':None,'g':None,'lb':None,'ok':False,'error':str(exc)})
    bad=sum(1 for r in rows if not r['ok'])
    return {'rows':rows,'summary':{'total':len(rows),'ok':len(rows)-bad,'bad':bad},'clean':bad==0}
def process_lines(lines):
    return process([str(r).strip() for r in lines if str(r).strip() and not str(r).strip().startswith('#')])
def render_csv(result):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator='\n')
    w.writerow(['input','normalized','kg','g','lb','status','error'])
    for r in result['rows']:
        w.writerow([r['input'],r['normalized'],'' if r['kg'] is None else r['kg'],'' if r['g'] is None else r['g'],'' if r['lb'] is None else r['lb'],'ok' if r['ok'] else 'bad',r['error']])
    return buf.getvalue()
def main(argv=None):
    p=argparse.ArgumentParser(description='Parse masses to kilograms, grams, pounds.')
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
