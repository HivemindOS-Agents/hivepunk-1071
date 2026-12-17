#!/usr/bin/env python3
"""Folder-alone self-test for letter_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from letter_counts import letter_counts, render_csv
SCRIPT=HERE/"letter_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=letter_counts("Aab!")
    assert r["rows"]==[{"index":1,"letter":"a","count":2},{"index":2,"letter":"b","count":1}]
    assert r["summary"]=={"total_letters":3,"distinct":2,"max_count":2,"min_count":1,"mean":1.5}
    assert letter_counts("")=={"rows":[],"summary":{"total_letters":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert letter_counts("123 !? é")["summary"]["total_letters"]==0
    assert letter_counts("ZzY")["rows"]==[{"index":1,"letter":"y","count":1},{"index":2,"letter":"z","count":2}]
    assert letter_counts("a\nB a")["summary"]["total_letters"]==3
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["letter","count"],["a","2"],["b","1"]]
    p=cli("--text","Aab"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","aaa b").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Aab!")
        p=cli(f); assert p.returncode==0 and "a,2" in p.stdout
        p=cli("-",inp="xXy"); assert p.returncode==0 and "x,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
