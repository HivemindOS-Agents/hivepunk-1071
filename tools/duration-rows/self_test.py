#!/usr/bin/env python3
"""Folder-alone self-test for duration_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from duration_rows import parse_duration, process, process_lines, render_csv
SCRIPT=HERE/"duration_rows.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_duration(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_duration("1h30m")=={"normalized":"1h 30m","total_seconds":5400}
    assert parse_duration("90s")=={"normalized":"1m 30s","total_seconds":90}
    assert parse_duration("1.5h")["total_seconds"]==5400 and parse_duration("1,5h")["total_seconds"]==5400
    assert parse_duration("2d")["total_seconds"]==172800 and parse_duration("0s")=={"normalized":"0s","total_seconds":0}
    assert parse_duration("500ms")["total_seconds"]==0.5 and parse_duration("500ms")["normalized"]=="0.5s"
    assert parse_duration("1d 2h 3m 4s")["normalized"]=="1d 2h 3m 4s" and parse_duration("1D")["total_seconds"]==86400
    assert parse_duration(" 2h ")["total_seconds"]==7200 and parse_duration("45m")["normalized"]=="45m"
    for bad in ["","10","-5m","abc","1x","1.5.2h",".5h","5.h","1h30","h","1 h x","10 m extra","--1h"]:
        expect_bad(bad)
    res=process(["1h","bogus","90s"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["total_seconds"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 30m ","1h"])
    assert [r["input"] for r in res["rows"]]==["30m","1h"]
    parsed=rows_of(render_csv(process(["1h30m","bogus"])))
    assert parsed[0]==["input","normalized","total_seconds","status","error"]
    assert parsed[1]==["1h30m","1h 30m","5400","ok",""] and parsed[2][3]=="bad" and parsed[2][2]==""
    p=cli("--text","90s","--text","1h"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:3]==["1h","1h","3600"]
    p=cli("--json","--text","2d","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["total_seconds"]==172800 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n1h\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["1h","bad"]
        p=cli("-",inp="10m\n"); assert p.returncode==0 and "600" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
