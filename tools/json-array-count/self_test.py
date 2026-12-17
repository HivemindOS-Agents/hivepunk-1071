#!/usr/bin/env python3
"""Folder-alone self-test for json_count.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from json_count import summarize_json, render_csv
SCRIPT=HERE/"json_count.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=summarize_json('[{"a":1},{"b":2}]')
    assert r=={"type":"array","count":2,"keys":["a","b"],"summary":{"type":"array","count":2,"key_count":2},"clean":True}
    assert summarize_json('{"b":1,"a":2}')["keys"]==["a","b"] and summarize_json('{"b":1}')["type"]=="object"
    assert summarize_json("[]")=={"type":"array","count":0,"keys":[],"summary":{"type":"array","count":0,"key_count":0},"clean":True}
    assert summarize_json("42")=={"type":"scalar","count":1,"keys":[],"summary":{"type":"scalar","count":1,"key_count":0},"clean":True}
    assert summarize_json('[1,2,3]')["keys"]==[] and summarize_json('"hi"')["type"]=="scalar"
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["metric","value"],["type","array"],["count","2"],["keys","a;b"]]
    p=cli("--text",'[{"a":1}]'); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text",'{"x":1}').stdout)["count"]==1
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.json"; f.write_text('[{"a":1},{"b":2}]')
        p=cli(f); assert p.returncode==0 and "a;b" in p.stdout
        p=cli("-",inp='{"a":1}'); assert p.returncode==0 and "object" in p.stdout
        for args in [(str(Path(td)/"missing.json"),),("--nope",),("--text",),("--text","{bad")]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    assert cli("--help").returncode==0
    print("PASS")
if __name__=="__main__": main()
