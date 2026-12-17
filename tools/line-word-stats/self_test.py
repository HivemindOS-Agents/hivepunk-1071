#!/usr/bin/env python3
"""Folder-alone self-test for line_stats.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from line_stats import stats_text, render_csv
SCRIPT=HERE/"line_stats.py"
TEXT="hello world\nfoo\n"
EXPECTED={"lines":2,"words":3,"characters":16,"longest_line":11,"avg_words_per_line":1.5}
def cli(*args,inp=None):
    return subprocess.run([sys.executable,str(SCRIPT),*[str(a) for a in args]],cwd=str(HERE),input=inp,capture_output=True,text=True,timeout=60)
def main():
    assert stats_text(TEXT)==EXPECTED
    assert stats_text("")=={"lines":0,"words":0,"characters":0,"longest_line":0,"avg_words_per_line":0}
    assert stats_text("one")=={"lines":1,"words":1,"characters":3,"longest_line":3,"avg_words_per_line":1.0}
    assert stats_text("a  b\n\nccc\n")["words"]==3 and stats_text("a  b\n\nccc\n")["lines"]==3
    rows=list(csv.reader(io.StringIO(render_csv(EXPECTED))))
    assert rows[0]==["metric","value"] and rows[1]==["lines","2"] and rows[-1]==["avg_words_per_line","1.5"]
    p=cli("--text","hello world","--text","foo"); assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
    assert json.loads(cli("--json","--text",TEXT).stdout)==EXPECTED
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"in.txt"; f.write_text(TEXT)
        p=cli(f); assert p.returncode==0 and "words,3" in p.stdout
        p=cli("-",inp=TEXT); assert p.returncode==0 and "characters,16" in p.stdout
        for args in [(str(Path(td)/"missing.txt"),),("--nope",),("--text",)]:
            p=cli(*args); assert p.returncode==2,(args,p.returncode,p.stdout,p.stderr)
    p=cli("--help"); assert p.returncode==0
    print("PASS")
if __name__=="__main__": main()
