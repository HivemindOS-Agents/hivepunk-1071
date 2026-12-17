#!/usr/bin/env python3
"""Folder-alone self-test for unique_lines.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from unique_lines import unique_lines, render_csv
SCRIPT=HERE/"unique_lines.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=unique_lines("a\nb\na\n\n\nb")
    assert r["rows"]==[{"index":1,"line":"a","first_line":1},{"index":2,"line":"b","first_line":2},{"index":3,"line":"","first_line":4}]
    assert r["summary"]=={"count_in":6,"count_out":3,"removed":3}
    assert unique_lines("")=={"rows":[],"summary":{"count_in":0,"count_out":0,"removed":0},"clean":True}
    assert unique_lines("a\nA\na ")["summary"]["count_out"]==3
    assert unique_lines("x\nx\nx")["summary"]["removed"]==2
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["index","first_line","line"],["1","1","a"],["2","2","b"],["3","4",""]]
    p=cli("--text","aa","--text","b","--text","aa"); assert p.returncode==0 and "2,2,b" in p.stdout,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","q").stdout)["summary"]["count_out"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("a\nb\na\n")
        p=cli(f); assert p.returncode==0 and "a" in p.stdout
        p=cli("-",inp="x\ny\nx"); assert p.returncode==0 and "2,2,y" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
