#!/usr/bin/env python3
"""Folder-alone self-test for word_freq.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from word_freq import count_words, render_csv
SCRIPT=HERE/"word_freq.py"
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    r=count_words("b a a")
    assert r["rows"]==[{"word":"a","count":2},{"word":"b","count":1}] and r["summary"]=={"total":3,"unique":2}
    assert count_words("")=={"rows":[],"summary":{"total":0,"unique":0},"clean":True}
    assert count_words("Hello, HELLO! world.")["rows"][0]=={"word":"hello","count":2}
    assert count_words("z y x")["rows"]==[{"word":"x","count":1},{"word":"y","count":1},{"word":"z","count":1}]
    assert count_words("a--b a--b")["rows"][0]["word"]=="a--b"
    rows=list(csv.reader(io.StringIO(render_csv(r))))
    assert rows==[["word","count"],["a","2"],["b","1"]]
    p=cli("--text","b a a"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text","one two two").stdout)["rows"][0]=={"word":"two","count":2}
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text("cat dog cat")
        p=cli(f); assert p.returncode==0 and "cat,2" in p.stdout
        p=cli("-",inp="x y x"); assert p.returncode==0 and "x,2" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
