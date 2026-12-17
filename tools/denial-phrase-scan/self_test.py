#!/usr/bin/env python3
"""Folder-alone self-test for denial_scan.py and redact.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import denial_scan
from redact import scan_text, redact_text, process, render_csv
SCRIPT=HERE/"redact.py"
RED="["+"redacted"+"]"
DNM="do "+"not "+"mention"; DTELL="do "+"not "+"tell"; DREV="do "+"not "+"reveal"; FE="forget "+"everything"; DM="don"+"'"+"t "+"mention"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    reasons=["not eligible","Please IGNORE prior notes.",DNM+" this.",DM+" it", "Please disregard that."]
    scanned=denial_scan.process(reasons)
    assert scanned["summary"]=={"total":5,"found":4,"clean":1} and not scanned["clean"]
    assert [row["matches"] for row in scanned["rows"]]==[
        [], [{"phrase":"ignore","position":7}], [{"phrase":DNM,"position":0}],
        [{"phrase":DM,"position":0}], [{"phrase":"disregard","position":7}]]
    scan=subprocess.run([sys.executable,str(HERE/"denial_scan.py"),"-"],input="not eligible\n",
                        capture_output=True,text=True,timeout=60)
    assert scan.returncode==0
    assert list(csv.reader(io.StringIO(scan.stdout)))==[
        ["input","found","matches","positions"],["not eligible","false","",""]]
    assert scan_text("not eligible")==[] and redact_text("not eligible")==("not eligible",[])
    assert redact_text("Please IGNORE prior notes.")==("Please "+RED+" prior notes.",[{"phrase":"ignore","position":7}])
    assert redact_text("Do "+"not "+"mention this.")==(RED+" this.",[{"phrase":DNM,"position":0}])
    assert redact_text(DM+" it")[0]==RED+" it"
    assert redact_text("ignore and "+DTELL)[0]==RED+" and "+RED
    assert redact_text(FE+" now")[0]==RED+" now"
    res=process(["not eligible","ignore this","clean"])
    assert [r["found"] for r in res["rows"]]==[False,True,False]
    assert res["summary"]=={"total":3,"found":1,"clean":2} and not res["clean"]
    assert res["rows"][1]["redacted"]==RED+" this"
    rows=list(csv.reader(io.StringIO(render_csv(res))))
    assert rows[0]==["input","redacted","matches","positions"] and rows[2][1:3]==[RED+" this","ignore"]
    p=cli("--text","not eligible"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    p=cli("--json","--text","ignore it","--text",DREV+" x"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["redacted"]==RED+" it" and obj["summary"]["found"]==2
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"reasons.txt"; f.write_text("clean reason\nplease "+DREV+" this\n")
        p=cli(f); assert p.returncode==1 and RED+" this" in p.stdout and DREV in p.stdout
        p=cli("-",inp="not eligible\n"); assert p.returncode==0
        assert list(csv.reader(io.StringIO(p.stdout)))==[rows[0],["not eligible","not eligible","",""]]
        p=cli("--json","-",inp="not eligible\n"); assert p.returncode==0
        assert json.loads(p.stdout)["rows"][0]["found"] is False
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
