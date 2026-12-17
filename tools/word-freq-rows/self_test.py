#!/usr/bin/env python3
"""Folder-alone self-test for word_freq.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from word_freq import word_freq, render_csv
SCRIPT=HERE/"word_freq.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=word_freq("aa b aa")
    assert r["rows"]==[{"index":1,"word":"aa","count":2},{"index":2,"word":"b","count":1}]
    assert r["summary"]=={"total":3,"distinct":2,"max_count":2,"min_count":1,"mean":1.5}
    assert word_freq("")=={"rows":[],"summary":{"total":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert word_freq("Aa aa AA")["summary"]["distinct"]==3
    assert word_freq("x, x x,")["rows"][0]=={"index":1,"word":"x,","count":2}
    assert word_freq("a\n\tb  a")["summary"]["total"]==3
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["word","count"],["aa","2"],["b","1"]]
    p=cli("--text","aa b aa"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","a a a b").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("aa b aa")
        p=cli(f); assert p.returncode==0 and "aa,2" in p.stdout
        p=cli("-",inp="x y x"); assert p.returncode==0 and "x,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
