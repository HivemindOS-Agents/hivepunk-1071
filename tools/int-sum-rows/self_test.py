#!/usr/bin/env python3
"""Folder-alone self-test for int_sum.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from int_sum import sum_ints, render_csv
SCRIPT=HERE/"int_sum.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=sum_ints("3 1 2")
    assert r["rows"]==[{"index":1,"value":3,"cumulative":3},{"index":2,"value":1,"cumulative":4},{"index":3,"value":2,"cumulative":6}]
    assert r["summary"]=={"count":3,"total":6,"min":1,"max":3,"mean":2.0}
    assert sum_ints("")=={"rows":[],"summary":{"count":0,"total":0,"min":None,"max":None,"mean":None},"clean":True}
    assert sum_ints("x -5 5 1.5 +2")["summary"]=={"count":3,"total":2,"min":-5,"max":5,"mean":2/3}
    assert sum_ints("007 -0")["rows"][0]["value"]==7
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["index","value","cumulative"],["1","3","3"],["2","1","4"],["3","2","6"]]
    p=cli("--text","3 1 2"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","10 -2").stdout)["summary"]["total"]==8
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("4 x 6")
        p=cli(f); assert p.returncode==0 and "2,6,10" in p.stdout
        p=cli("-",inp="-1 -2"); assert p.returncode==0 and "-3" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
