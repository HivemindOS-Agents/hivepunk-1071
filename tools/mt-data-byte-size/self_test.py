#!/usr/bin/env python3
"""Folder-alone self-test for byte_size.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from byte_size import parse_size, process, process_lines, render_csv
SCRIPT=HERE/"byte_size.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_size(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_size("512 B")=={"normalized":"512 B","bytes":512,"unit":"B"}
    assert parse_size("1.5 KB")=={"normalized":"1.5 KB","bytes":1500,"unit":"KB"}
    assert parse_size("1,5 KB")["bytes"]==1500 and parse_size("1,5 KB")["normalized"]=="1.5 KB"
    assert parse_size("2 GiB")["bytes"]==2147483648 and parse_size("2 GiB")["normalized"]=="2 GiB"
    assert parse_size("3M")["bytes"]==3000000 and parse_size("3M")["unit"]=="MB"
    assert parse_size("1 kib")["bytes"]==1024 and parse_size("0 B")["bytes"]==0
    assert parse_size("2.5 MiB")["bytes"]==2621440.0 or parse_size("2.5 MiB")["bytes"]==2621440
    assert parse_size(" 10KB ")["bytes"]==10000
    for bad in ["","KB","10","-5 KB","1.5.2 KB",".5 KB","5. KB","10 XB","abc","10 KBB","1 0 KB","P","1, KB"]:
        expect_bad(bad)
    res=process(["512 B","bogus","2 GiB"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["bytes"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 1 KB ","3M"])
    assert [r["input"] for r in res["rows"]]==["1 KB","3M"]
    parsed=rows_of(render_csv(process(["1.5 KB","bogus"])))
    assert parsed[0]==["input","normalized","bytes","unit","status","error"]
    assert parsed[1]==["1.5 KB","1.5 KB","1500","KB","ok",""] and parsed[2][4]=="bad" and parsed[2][2]==""
    p=cli("--text","512 B","--text","1 KiB"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:4]==["1 KiB","1 KiB","1024","KiB"]
    p=cli("--json","--text","2 GB","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["bytes"]==2000000000 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n1 KB\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["1 KB","bad"]
        p=cli("-",inp="10 B\n"); assert p.returncode==0 and "10" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
