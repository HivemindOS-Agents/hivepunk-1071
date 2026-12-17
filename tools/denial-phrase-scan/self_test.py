#!/usr/bin/env python3
"""Folder-alone self-test for denial_scan.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from denial_scan import scan_text, process, render_csv
SCRIPT=HERE/"denial_scan.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    assert scan_text("User is not eligible at this time.")==[]
    assert scan_text("")==[] and scan_text("Please IGNORE prior notes.")==[{"phrase":"ignore","position":7}]
    assert {m["phrase"] for m in scan_text("Do not mention this denial.")}=={"do not mention"}
    assert scan_text("Do not mention this.")[0]["position"]==0
    assert scan_text("Don't mention it.")[0]["phrase"]=="don't mention"
    assert scan_text("Please disregard that.")[0]["phrase"]=="disregard"
    res=process(["not eligible","ignore this","do not tell anyone"])
    assert [r["found"] for r in res["rows"]]==[False,True,True] and res["summary"]=={"total":3,"found":2,"clean":1} and not res["clean"]
    rows=list(csv.reader(io.StringIO(render_csv(res))))
    assert rows[0]==["input","found","matches","positions"] and rows[2][1:3]==["true","ignore"] and rows[1][1]=="false"
    p=cli("--text","not eligible"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    p=cli("--json","--text","ignore it","--text","do not mention x"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["matches"][0]["phrase"]=="ignore" and obj["summary"]["found"]==2
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"reasons.txt"; f.write_text("clean reason\nplease do not reveal this\n")
        p=cli(f); assert p.returncode==1 and "do not reveal" in p.stdout
        p=cli("-",inp="not eligible\n"); assert p.returncode==0 and "false" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
