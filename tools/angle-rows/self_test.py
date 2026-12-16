#!/usr/bin/env python3
"""Folder-alone self-test for angle_rows.py (temp fixtures only)."""
import csv, io, json, math, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from angle_rows import parse_angle, process, process_lines, render_csv
SCRIPT=HERE/"angle_rows.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_angle(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_angle("180deg")=={"normalized":"180 deg","degrees":180,"radians":3.1415926536}
    assert parse_angle("1turn")["degrees"]==360 and parse_angle("0.5 rev")["degrees"]==180
    assert parse_angle("100grad")["degrees"]==90 and parse_angle("200 gon")["degrees"]==180
    assert abs(parse_angle("3.1415926536rad")["degrees"]-180)<1e-6
    assert parse_angle("-90deg")["degrees"]==-90 and parse_angle("-90deg")["radians"]==-1.5707963268
    assert parse_angle("1,5turn")["degrees"]==540 and parse_angle(" 45 Degrees ")["degrees"]==45
    assert parse_angle("0deg")["degrees"]==0 and parse_angle("2circle")["degrees"]==720
    for bad in ["","180","deg","abc","180x","1.5.2deg",".5deg","5.deg","180 deg extra","--1deg","180d"]:
        expect_bad(bad)
    res=process(["180deg","bogus","1turn"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["degrees"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 30deg ","1turn"])
    assert [r["input"] for r in res["rows"]]==["30deg","1turn"]
    parsed=rows_of(render_csv(process(["180deg","bogus"])))
    assert parsed[0]==["input","normalized","degrees","radians","status","error"]
    assert parsed[1]==["180deg","180 deg","180","3.1415926536","ok",""] and parsed[2][4]=="bad" and parsed[2][2]==""
    p=cli("--text","90deg","--text","1turn"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:3]==["1turn","360 deg","360"]
    p=cli("--json","--text","100grad","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["degrees"]==90 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n180deg\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["180deg","bad"]
        p=cli("-",inp="90deg\n"); assert p.returncode==0 and "1.5707963268" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
