#!/usr/bin/env python3
"""Folder-alone self-test for csv_count.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from csv_count import count_records, render_csv
SCRIPT=HERE/"csv_count.py"
TEXT="a,b\n1,2\n3,4\n"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=count_records(TEXT)
    assert r["header"]==["a","b"] and r["summary"]=={"total":2,"columns":2,"blank":0,"consistent":True}
    assert r["rows"]==[{"index":1,"fields":["1","2"]},{"index":2,"fields":["3","4"]}]
    assert count_records("") == {"header":[],"rows":[],"summary":{"total":0,"columns":0,"blank":0,"consistent":True},"clean":True}
    assert count_records("a,b\n1\n")["summary"]["consistent"] is False
    assert count_records('a,b\n"x,y",2\n')["rows"][0]["fields"]==["x,y","2"]
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["index","fields"],["1","1;2"],["2","3;4"]]
    p=cli("--text","a,b","--text","1,2"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text",TEXT).stdout)["summary"]["total"]==2
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.csv"; f.write_text(TEXT)
        p=cli(f); assert p.returncode==0 and "1;2" in p.stdout
        p=cli("-",inp=TEXT); assert p.returncode==0 and "3;4" in p.stdout
        for args in [(str(Path(td)/"missing.csv"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
