#!/usr/bin/env python3
"""Folder-alone self-test for byte_size_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from byte_size_rows import parse_bytes, process, process_lines, render_csv
SCRIPT=HERE/"byte_size_rows.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_bytes(v)
    except ValueError: return
    raise AssertionError("expected bad for %r"%(v,))
def main():
    assert parse_bytes("500B")=={"normalized":"500 B","bytes":500}
    assert parse_bytes("1.5KiB")=={"normalized":"1536 B","bytes":1536}
    assert parse_bytes("1,5KiB")["bytes"]==1536 and parse_bytes("2MB")["bytes"]==2000000
    assert parse_bytes("1MiB")["bytes"]==1048576 and parse_bytes("1 MB")["bytes"]==1000000
    assert parse_bytes("1gib")["bytes"]==1073741824 and parse_bytes("1GB")["bytes"]==1000000000
    assert parse_bytes("0B")["bytes"]==0 and parse_bytes(" 10 KB ")["bytes"]==10000
    assert parse_bytes("1.5B")["bytes"]==1.5 and parse_bytes("1.5B")["normalized"]=="1.5 B"
    assert parse_bytes("2TiB")["bytes"]==2*1024**4 and parse_bytes("3PB")["bytes"]==3*1000**5
    for bad in ["","10","-5KB","abc","10XB",".5KB","5.KB","10 KB extra","KB","1.5.2KB","--1KB","10K"]:
        expect_bad(bad)
    res=process(["1KB","bogus","1KiB"])
    assert [r["ok"] for r in res["rows"]]==[True,False,True] and res["summary"]=={"total":3,"ok":2,"bad":1} and not res["clean"]
    assert res["rows"][1]["bytes"] is None and res["rows"][1]["error"]
    res=process_lines(["# c",""," 30B ","1KB"])
    assert [r["input"] for r in res["rows"]]==["30B","1KB"]
    parsed=rows_of(render_csv(process(["1.5KiB","bogus"])))
    assert parsed[0]==["input","normalized","bytes","status","error"]
    assert parsed[1]==["1.5KiB","1536 B","1536","ok",""] and parsed[2][3]=="bad" and parsed[2][2]==""
    p=cli("--text","1KB","--text","1KiB"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert rows_of(p.stdout)[2][:3]==["1KiB","1024 B","1024"]
    p=cli("--json","--text","2MB","--text","nope"); assert p.returncode==1
    obj=json.loads(p.stdout); assert obj["rows"][0]["bytes"]==2000000 and obj["summary"]["bad"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("# h\n1KB\n\nbad\n")
        p=cli(f); assert p.returncode==1 and [r[0] for r in rows_of(p.stdout)[1:]]==["1KB","bad"]
        p=cli("-",inp="10B\n"); assert p.returncode==0 and "10 B" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
