#!/usr/bin/env python3
"""Folder-alone self-test for byte_size.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from byte_size import parse_size, process, process_lines, render_csv
SCRIPT=HERE/'byte_size.py'
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_size(v)
    except ValueError: return
    raise AssertionError('expected bad for %r'%(v,))
def main():
    assert parse_size('1KB')=={'normalized':'1000 B','bytes':1000,'kb':1,'mb':0.001}
    assert parse_size('1KiB')['bytes']==1024 and parse_size('1KiB')['kb']==1.024
    assert parse_size('512B')['mb']==0.000512 and parse_size('512B')['bytes']==512
    assert parse_size('1.5MB')['bytes']==1500000 and parse_size('1,5MB')['bytes']==1500000
    assert parse_size(' 2 GB ')['bytes']==2000000000 and parse_size('1MiB')['bytes']==1048576
    assert parse_size('1 megabytes')['bytes']==1000000 and parse_size('3bytes')['bytes']==3
    assert parse_size('0KB')['bytes']==0 and parse_size('1TB')['mb']==1000000
    assert parse_size('1GiB')['bytes']==1073741824
    for bad in ['','1','-1KB','abc','1X','.5KB','5.KB','1 KB extra','1KBS','1 kb'.upper()+'s' ]:
        expect_bad(bad)
    res=process(['1KB','bogus','512B'])
    assert [r['ok'] for r in res['rows']]==[True,False,True] and res['summary']=={'total':3,'ok':2,'bad':1} and not res['clean']
    assert res['rows'][1]['bytes'] is None and res['rows'][1]['error']
    res=process_lines(['# c','',' 10B ','1MiB'])
    assert [r['input'] for r in res['rows']]==['10B','1MiB']
    parsed=rows_of(render_csv(process(['1KB','bogus'])))
    assert parsed[0]==['input','normalized','bytes','kb','mb','status','error']
    assert parsed[1]==['1KB','1000 B','1000','1','0.001','ok',''] and parsed[2][5]=='bad' and parsed[2][2]==''
    p=cli('--text','2KB','--text','1KiB'); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:4]==['1KiB','1024 B','1024','1.024']
    p=cli('--json','--text','1MB','--text','nope'); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj['rows'][0]['bytes']==1000000 and obj['summary']['bad']==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'in.txt'; f.write_text('# h\n1KB\n\nbad\n')
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==['1KB','bad']
        p=cli('-',inp='512B\n'); assert p.returncode==0 and '512 B' in p.stdout
        for args in [(str(Path(td)/'missing.txt'),),('--nope',),('--text',)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli('--help'); assert p.returncode==0
    print('PASS')
if __name__=='__main__': main()
