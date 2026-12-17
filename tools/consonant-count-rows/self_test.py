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
    r=consonant_counts("Abc xyz!")
    assert r["rows"]==[{"index":1,"consonant":"b","count":1},{"index":2,"consonant":"c","count":1},{"index":3,"consonant":"x","count":1},{"index":4,"consonant":"y","count":1},{"index":5,"consonant":"z","count":1}]
    assert r["summary"]=={"total_consonants":5,"distinct":5,"max_count":1,"min_count":1,"mean":1.0}
    assert consonant_counts("")=={"rows":[],"summary":{"total_consonants":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert consonant_counts("aeiou AEIOU 123 \u00e9")["summary"]["total_consonants"]==0
    assert consonant_counts("Bb C")["rows"]==[{"index":1,"consonant":"b","count":2},{"index":2,"consonant":"c","count":1}]
    assert consonant_counts("a\nB b")["summary"]["total_consonants"]==2
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["consonant","count"],["b","1"],["c","1"],["x","1"],["y","1"],["z","1"]]
    p=cli("--text","Abc xyz"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","bbb c").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Abc xyz!")
        p=cli(f); assert p.returncode==0 and "b,1" in p.stdout
        p=cli("-",inp="x yy z"); assert p.returncode==0 and "y,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
