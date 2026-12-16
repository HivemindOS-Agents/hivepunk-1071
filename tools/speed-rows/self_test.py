#!/usr/bin/env python3
"""Folder-alone self-test for speed_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from speed_rows import parse_speed, process, process_lines, render_csv
SCRIPT=HERE/"speed_rows.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_speed(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_speed("100km/h")=={"normalized":"100 km/h","kmh":100,"ms":27.7777777778,"mph":62.1371192237}
    assert parse_speed("60mph")["kmh"]==96.56064 and parse_speed("10m/s")["kmh"]==36
    assert parse_speed("10M/S")["kmh"]==36 and parse_speed("1,5mps")["kmh"]==5.4
    assert parse_speed("10kn")["kmh"]==18.52 and parse_speed("1 knots")["kmh"]==1.852
    assert parse_speed("0km/h")["kmh"]==0 and parse_speed(" 36 KM/H ")["ms"]==10
    assert parse_speed("36kmh")["kmh"]==36 and parse_speed("100KM/H")["kmh"]==100
    for bad in ["","100","-5km/h","abc","100x",".5km/h","5.km/h","100 km/h extra","km/h","1.5.2mph","--1mph","100kph"]:
        expect_bad(bad)
    res=process(["100km/h","bogus","10m/s"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["kmh"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 30km/h ","1kn"])
    assert [r["input"] for r in res["rows"]]==["30km/h","1kn"]
    parsed=rows_of(render_csv(process(["100km/h","bogus"])))
    assert parsed[0]==["input","normalized","kmh","ms","mph","status","error"]
    assert parsed[1]==["100km/h","100 km/h","100","27.7777777778","62.1371192237","ok",""] and parsed[2][5]=="bad" and parsed[2][2]==""
    p=cli("--text","36km/h","--text","10m/s"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:3]==["10m/s","36 km/h","36"]
    p=cli("--json","--text","60mph","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["kmh"]==96.56064 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n100km/h\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["100km/h","bad"]
        p=cli("-",inp="10m/s\n"); assert p.returncode==0 and "36 km/h" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
