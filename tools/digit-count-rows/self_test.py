#!/usr/bin/env python3
"""Folder-alone self-test for digit_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from digit_counts import digit_counts, render_csv
SCRIPT=HERE/"digit_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=digit_counts("a112!")
    assert r["rows"]==[{"index":1,"digit":"1","count":2},{"index":2,"digit":"2","count":1}]
    assert r["summary"]=={"total_digits":3,"distinct":2,"max_count":2,"min_count":1,"mean":1.5}
    assert digit_counts("")=={"rows":[],"summary":{"total_digits":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert digit_counts("abc !? \u00e9")["summary"]["total_digits"]==0
    assert digit_counts("909")["rows"]==[{"index":1,"digit":"0","count":1},{"index":2,"digit":"9","count":2}]
    assert digit_counts("3\n0 3")["summary"]["total_digits"]==3
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["digit","count"],["1","2"],["2","1"]]
    p=cli("--text","a112"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","777 1").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("a112!")
        p=cli(f); assert p.returncode==0 and "1,2" in p.stdout
        p=cli("-",inp="x5y55"); assert p.returncode==0 and "5,3" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
