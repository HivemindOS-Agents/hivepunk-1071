#!/usr/bin/env python3
"""Folder-alone self-test for hex_colors.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from hex_colors import parse_color, process, process_lines, render_csv
SCRIPT = HERE / "hex_colors.py"
def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE), input=inp, capture_output=True, text=True, timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_color(v)
    except ValueError: return
    raise AssertionError("expected bad for %r" % (v,))
def main():
    assert parse_color("#f00") == {"normalized": "#FF0000", "r": 255, "g": 0, "b": 0, "luminance": 54.213}
    assert parse_color("00ff00")["normalized"] == "#00FF00" and parse_color("#000000")["luminance"] == 0
    assert parse_color(" #aBc ")["normalized"] == "#AABBCC"
    for bad in ["", "#", "#ff", "#ffff", "#gggggg", "red", "#ff00000", "##fff", "#12 34"]:
        expect_bad(bad)
    res = process(["#f00", "bogus", "#00FF00"])
    assert [r["ok"] for r in res["rows"]] == [True, False, True] and res["summary"]["bad"] == 1 and not res["clean"]
    assert res["rows"][1]["r"] is None and res["rows"][1]["error"]
    res = process_lines(["# comment", "", " #123 ", "abc"])
    assert [r["input"] for r in res["rows"]] == ["#123", "abc"]
    parsed = rows_of(render_csv(process(["#f00", "bogus"])))
    assert parsed[0] == ["input", "normalized", "r", "g", "b", "luminance", "status", "error"]
    assert parsed[1] == ["#f00", "#FF0000", "255", "0", "0", "54.213", "ok", ""] and parsed[2][6] == "bad"
    p = cli("--text", "#f00", "--text", "00f"); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    assert rows_of(p.stdout)[2][:2] == ["00f", "#0000FF"]
    p = cli("--json", "--text", "#fff", "--text", "nope"); assert p.returncode == 1
    obj = json.loads(p.stdout); assert obj["rows"][0]["r"] == 255 and obj["summary"]["bad"] == 1
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "in.txt"; f.write_text("# c\n#f00\n\nbad\n")
        p = cli(f); assert p.returncode == 1 and [r[0] for r in rows_of(p.stdout)[1:]] == ["#f00", "bad"]
        p = cli("-", inp="10f\n"); assert p.returncode == 0 and "#1100FF" in p.stdout
        for args in [(str(Path(td) / "missing.txt"),), ("--nope",), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    p = cli("--help"); assert p.returncode == 0
    print("PASS")
if __name__ == "__main__": main()
