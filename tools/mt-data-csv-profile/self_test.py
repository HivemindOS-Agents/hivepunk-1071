#!/usr/bin/env python3
"""Folder-alone self-test for csv_profile.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from csv_profile import profile_csv, render_csv
SCRIPT=HERE/"csv_profile.py"
SAMPLE="name,age,score,active,city\nAlice,30,9.5,true,NYC\nBob,,8.0,false,LA\nCarol,41,9.5,true,NYC\n"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def expect_bad(v):
    try: profile_csv(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    r=profile_csv(SAMPLE)
    assert r["row_count"]==3 and r["column_count"]==5
    by={c["name"]:c for c in r["columns"]}
    assert by["name"]=={"name":"name","type":"text","rows":3,"missing":0,"distinct":3}
    assert by["age"]["type"]=="integer" and by["age"]["missing"]==1 and by["age"]["distinct"]==2
    assert by["score"]["type"]=="number" and by["score"]["distinct"]==2
    assert by["active"]["type"]=="boolean" and by["city"]["distinct"]==2
    assert profile_csv("a,b\n,\n,\n")["columns"][0]["type"]=="empty"
    assert profile_csv("a\n-3\n+4\n")["columns"][0]["type"]=="integer"
    assert profile_csv("a\n1e3\n")["columns"][0]["type"]=="number"
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows[0]==["column","type","rows","missing","distinct"] and rows[2]==["age","integer","3","1","2"]
    for bad in ["","a,a\n1,2\n","a,\n1,2\n","a,b\n1\n","a,b\n1,2,3\n",",\n1,2\n"]:
        expect_bad(bad)
    assert profile_csv("a,b\n1,x\n")["row_count"]==1
    p=cli("--text",SAMPLE); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert list(csv.reader(io.StringIO(p.stdout)))[1][:2]==["name","text"]
    p=cli("--json","--text",SAMPLE); assert p.returncode==0
    assert json.loads(p.stdout)["columns"][1]["missing"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.csv"; f.write_text(SAMPLE)
        p=cli(f); assert p.returncode==0 and "age,integer" in p.stdout
        p=cli("-",inp=SAMPLE); assert p.returncode==0 and "rows" not in p.stdout.splitlines()[0]
        p=cli(Path(td)/"missing.csv"); assert p.returncode==2
        p=cli("--text","a,a\n1,2\n"); assert p.returncode==2 and "duplicate" in p.stderr
        for args in [("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
