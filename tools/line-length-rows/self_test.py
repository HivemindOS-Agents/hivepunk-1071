#!/usr/bin/env python3
"""Folder-alone self-test for line_lengths.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from line_lengths import line_lengths, render_csv
SCRIPT=HERE/"line_lengths.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=line_lengths("aa\nb\nccc")
    assert r["rows"]==[{"index":1,"length":2},{"index":2,"length":1},{"index":3,"length":3}]
    assert r["summary"]=={"count":3,"total":6,"min":1,"max":3,"mean":2.0,"blank":0}
    assert line_lengths("")=={"rows":[],"summary":{"count":0,"total":0,"min":None,"max":None,"mean":None,"blank":0},"clean":True}
    assert line_lengths("a\n\nbb\n")["summary"]=={"count":3,"total":3,"min":0,"max":2,"mean":1.0,"blank":1}
    assert line_lengths("éé\nx")["rows"][0]["length"]==2
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["index","length"],["1","2"],["2","1"],["3","3"]]
    p=cli("--text","aa","--text","b"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","aaaa").stdout)["summary"]["mean"]==4.0
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("aa\nb\nccc\n")
        p=cli(f); assert p.returncode==0 and "3,3" in p.stdout
        p=cli("-",inp="x\nyy"); assert p.returncode==0 and "2,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
