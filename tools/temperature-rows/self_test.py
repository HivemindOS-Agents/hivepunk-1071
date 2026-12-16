#!/usr/bin/env python3
"""Folder-alone self-test for temperature_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from temperature_rows import parse_temperature, process, process_lines, render_csv
SCRIPT=HERE/"temperature_rows.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_temperature(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_temperature("100C")=={"normalized":"100 C","celsius":100,"fahrenheit":212,"kelvin":373.15}
    assert parse_temperature("32F")["celsius"]==0 and parse_temperature("32F")["kelvin"]==273.15
    assert parse_temperature("273.15K")["celsius"]==0 and parse_temperature("273.15K")["fahrenheit"]==32
    assert parse_temperature("-40F")["celsius"]==-40 and parse_temperature("-40C")["fahrenheit"]==-40
    assert parse_temperature("0K")["celsius"]==-273.15 and parse_temperature("1,5C")["celsius"]==1.5
    assert parse_temperature(" 37 celsius ")["fahrenheit"]==98.6 and parse_temperature("98.6 Fahrenheit")["celsius"]==37
    assert parse_temperature("+20C")["celsius"]==20 and parse_temperature("0C")["kelvin"]==273.15
    for bad in ["","100","-1K","-300C","abc","100X",".5C","5.C","100 C extra","--1C","100CC"]:
        expect_bad(bad)
    res=process(["100C","bogus","32F"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["celsius"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 30C ","1F"])
    assert [r["input"] for r in res["rows"]]==["30C","1F"]
    parsed=rows_of(render_csv(process(["100C","bogus"])))
    assert parsed[0]==["input","normalized","celsius","fahrenheit","kelvin","status","error"]
    assert parsed[1]==["100C","100 C","100","212","373.15","ok",""] and parsed[2][5]=="bad" and parsed[2][2]==""
    p=cli("--text","0C","--text","100C"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:4]==["100C","100 C","100","212"]
    p=cli("--json","--text","273.15K","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["celsius"]==0 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n100C\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["100C","bad"]
        p=cli("-",inp="32F\n"); assert p.returncode==0 and "273.15" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
