#!/usr/bin/env python3
"""Folder-alone self-test for punctuation_counts.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from punctuation_counts import punctuation_counts, render_csv
SCRIPT=HERE/"punctuation_counts.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=punctuation_counts("Hi!! Bye?")
    assert r["rows"]==[{"index":1,"character":"!","count":2},{"index":2,"character":"?","count":1}]
    assert r["summary"]=={"total_punctuation":3,"distinct":2,"max_count":2,"min_count":1,"mean":1.5}
    assert punctuation_counts("")=={"rows":[],"summary":{"total_punctuation":0,"distinct":0,"max_count":None,"min_count":None,"mean":None},"clean":True}
    assert punctuation_counts("abc 123 \u00e9\u00ab")["summary"]["total_punctuation"]==0
    assert punctuation_counts("a,b. b,")["rows"]==[{"index":1,"character":",","count":2},{"index":2,"character":".","count":1}]
    assert punctuation_counts("x\n! !")["summary"]["total_punctuation"]==2
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["character","count"],["!","2"],["?","1"]]
    p=cli("--text","Hi!!"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","??? !").stdout)["summary"]["max_count"]==3
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("Hi!! Bye?")
        p=cli(f); assert p.returncode==0 and "!,2" in p.stdout
        p=cli("-",inp="x...y."); assert p.returncode==0 and ".,4" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
