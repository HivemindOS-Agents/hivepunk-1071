#!/usr/bin/env python3
"""Folder-alone self-test for word_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from word_counts import word_counts, render_csv
SCRIPT=HERE/"word_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=word_counts("Hi hi! Bye?")
    assert r["rows"]==[{"index":1,"word":"bye","count":1},{"index":2,"word":"hi","count":2}]
    assert r["summary"]=={"total_words":3,"distinct":2,"max_count":2,"min_count":1,"mean":1.5}
    assert word_counts("")=={"rows":[],"summary":{"total_words":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert word_counts("! ? ... \u00e9")["summary"]["total_words"]==0
    assert word_counts("A1 a1 B2")["rows"]==[{"index":1,"word":"a1","count":2},{"index":2,"word":"b2","count":1}]
    assert word_counts("one\ntwo one")["summary"]["total_words"]==3
    assert word_counts("don't")["rows"]==[{"index":1,"word":"don","count":1},{"index":2,"word":"t","count":1}]
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["word","count"],["bye","1"],["hi","2"]]
    p=cli("--text","Hi hi"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","x x x y").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Hi hi! Bye?")
        p=cli(f); assert p.returncode==0 and "hi,2" in p.stdout
        p=cli("-",inp="xX y"); assert p.returncode==0 and "xx,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
