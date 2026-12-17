#!/usr/bin/env python3
"""Folder-alone self-test for whitespace_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from whitespace_counts import whitespace_counts, render_csv
SCRIPT=HERE/"whitespace_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=whitespace_counts("Hi \t\n")
    assert r["rows"]==[{"index":1,"whitespace":"newline","count":1},{"index":2,"whitespace":"space","count":1},{"index":3,"whitespace":"tab","count":1}]
    assert r["summary"]=={"total_whitespace":3,"distinct":3,"max_count":1,"min_count":1,"mean":1.0}
    assert whitespace_counts("")=={"rows":[],"summary":{"total_whitespace":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert whitespace_counts("abc123 !?\u00a0")["summary"]["total_whitespace"]==0
    assert whitespace_counts("a  b\r\r")["rows"]==[{"index":1,"whitespace":"carriage_return","count":2},{"index":2,"whitespace":"space","count":2}]
    assert whitespace_counts("x\v\f")["summary"]["total_whitespace"]==2
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["whitespace","count"],["newline","1"],["space","1"],["tab","1"]]
    p=cli("--text","Hi there"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","a   b").stdout)["summary"]["max_count"]>=3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Hi \t\n")
        p=cli(f); assert p.returncode==0 and "tab,1" in p.stdout
        p=cli("-",inp="x  y"); assert p.returncode==0 and "space,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
