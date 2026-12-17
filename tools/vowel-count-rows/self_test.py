#!/usr/bin/env python3
"""Folder-alone self-test for vowel_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from vowel_counts import vowel_counts, render_csv
SCRIPT=HERE/"vowel_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=vowel_counts("Abc E!")
    assert r["rows"]==[{"index":1,"vowel":"a","count":1},{"index":2,"vowel":"e","count":1}]
    assert r["summary"]=={"total_vowels":2,"distinct":2,"max_count":1,"min_count":1,"mean":1.0}
    assert vowel_counts("")=={"rows":[],"summary":{"total_vowels":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert vowel_counts("bcdfg 123 \u00e9\u00fc")["summary"]["total_vowels"]==0
    assert vowel_counts("Ae IoU a")["rows"]==[{"index":1,"vowel":"a","count":2},{"index":2,"vowel":"e","count":1},{"index":3,"vowel":"i","count":1},{"index":4,"vowel":"o","count":1},{"index":5,"vowel":"u","count":1}]
    assert vowel_counts("a\nE a")["summary"]["total_vowels"]==3
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["vowel","count"],["a","1"],["e","1"]]
    p=cli("--text","Abc E"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","aaa e").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Abc E!")
        p=cli(f); assert p.returncode==0 and "a,1" in p.stdout
        p=cli("-",inp="x oo y"); assert p.returncode==0 and "o,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
