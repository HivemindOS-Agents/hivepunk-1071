#!/usr/bin/env python3
"""Folder-alone self-test for consonant_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from consonant_counts import consonant_counts, render_csv
SCRIPT=HERE/"consonant_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=consonant_counts("Abc y!")
    assert r["rows"]==[{"index":1,"consonant":"b","count":1},{"index":2,"consonant":"c","count":1},{"index":3,"consonant":"y","count":1}]
    assert r["summary"]=={"total_consonants":3,"distinct":3,"max_count":1,"min_count":1,"mean":1.0}
    assert consonant_counts("")=={"rows":[],"summary":{"total_consonants":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert consonant_counts("AEIOU aeiou 123 !? \u00e9")["summary"]["total_consonants"]==0
    assert consonant_counts("BbB c")["rows"]==[{"index":1,"consonant":"b","count":3},{"index":2,"consonant":"c","count":1}]
    assert consonant_counts("x\nYz z")["summary"]["total_consonants"]==4
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["consonant","count"],["b","1"],["c","1"],["y","1"]]
    p=cli("--text","Abc y"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","bbb c").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Abc y!")
        p=cli(f); assert p.returncode==0 and "b,1" in p.stdout
        p=cli("-",inp="x zz y"); assert p.returncode==0 and "z,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
