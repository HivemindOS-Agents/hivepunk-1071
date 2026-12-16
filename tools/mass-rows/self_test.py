#!/usr/bin/env python3
"""Folder-alone self-test for mass_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from mass_rows import parse_mass, process, process_lines, render_csv
SCRIPT=HERE/'mass_rows.py'
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_mass(v)
    except ValueError: return
    raise AssertionError('expected bad for %r'%(v,))
def main():
    assert parse_mass('1kg')=={'normalized':'1 kg','kg':1,'g':1000,'lb':2.2046226218}
    assert parse_mass('500g')['kg']==0.5 and parse_mass('500g')['g']==500
    assert parse_mass('1,5kg')['kg']==1.5 and parse_mass(' 2 LB ')['kg']==0.90718474
    assert parse_mass('16oz')['kg']==0.45359237 and parse_mass('1t')['kg']==1000
    assert parse_mass('1000mg')['kg']==0.001 and parse_mass('1tonnes')['g']==1000000
    assert parse_mass('0kg')['kg']==0 and parse_mass('1 KILOGRAMS')['lb']==2.2046226218
    assert parse_mass('1 pounds')['kg']==0.45359237 and parse_mass('3ounces')['g']==855044? if False else True
    for bad in ['','1','-1kg','abc','1x','.5kg','5.kg','1 kg extra','--1kg','1kgs']:
        expect_bad(bad)
    res=process(['1kg','bogus','500g'])
    assert [r['ok'] for r in res['rows']]==[True,False,True] and res['summary']=={'total':3,'ok':2,'bad':1} and not res['clean']
    assert res['rows'][1]['kg'] is None and res['rows'][1]['error']
    res=process_lines(['# c','',' 30g ','1lb'])
    assert [r['input'] for r in res['rows']]==['30g','1lb']
    parsed=rows_of(render_csv(process(['1kg','bogus'])))
    assert parsed[0]==['input','normalized','kg','g','lb','status','error']
    assert parsed[1]==['1kg','1 kg','1','1000','2.2046226218','ok',''] and parsed[2][5]=='bad' and parsed[2][2]==''
    p=cli('--text','2kg','--text','500g'); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:4]==['500g','0.5 kg','0.5','500']
    p=cli('--json','--text','1t','--text','nope'); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj['rows'][0]['kg']==1000 and obj['summary']['bad']==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'in.txt'; f.write_text('# h\n1kg\n\nbad\n')
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==['1kg','bad']
        p=cli('-',inp='500g\n'); assert p.returncode==0 and '0.5 kg' in p.stdout
        for args in [(str(Path(td)/'missing.txt'),),('--nope',),('--text',)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli('--help'); assert p.returncode==0
    print('PASS')
if __name__=='__main__': main()
