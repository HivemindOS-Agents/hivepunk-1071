#!/usr/bin/env python3
"""Folder-alone self-test for percent_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from percent_rows import parse_percent, process, process_lines, render_csv
SCRIPT = HERE / "percent_rows.py"
def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE), input=inp, capture_output=True, text=True, timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_percent(v)
    except ValueError: return
    raise AssertionError("expected bad for %r" % (v,))
def main():
    assert parse_percent("45%") == {"normalized": "45%", "percent_points": 45, "fraction": 0.45, "basis_points": 4500}
    assert parse_percent("0.45") == parse_percent("45%")
    assert parse_percent("45,5%")["fraction"] == 0.455 and parse_percent("45,5%")["basis_points"] == 4550
    assert parse_percent("-10 %")["normalized"] == "-10%" and parse_percent("-10 %")["basis_points"] == -1000
    assert parse_percent("100%")["fraction"] == 1 and parse_percent("0%")["fraction"] == 0
    assert parse_percent("12.50%")["normalized"] == "12.5%" and parse_percent("1")["percent_points"] == 100
    assert parse_percent("0.00005")["basis_points"] == 1
    for bad in ["", "%", "abc", "45%%", ".5%", "5.%", "- %", "1 0%", "45% extra", "--5%"]:
        expect_bad(bad)
    res = process(["45%", "bogus", "0.25"])
    assert [r["ok"] for r in res["rows"]] == [True, False, True] and res["summary"]["bad"] == 1 and not res["clean"]
    assert res["rows"][1]["fraction"] is None and res["rows"][1]["error"]
    res = process_lines(["# c", "", " 50% ", "0.5"])
    assert [r["input"] for r in res["rows"]] == ["50%", "0.5"]
    parsed = rows_of(render_csv(process(["45%", "bogus"])))
    assert parsed[0] == ["input", "normalized", "percent_points", "fraction", "basis_points", "status", "error"]
    assert parsed[1] == ["45%", "45%", "45", "0.45", "4500", "ok", ""] and parsed[2][5] == "bad"
    p = cli("--text", "45%", "--text", "0.25"); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    assert rows_of(p.stdout)[2][:5] == ["0.25", "25%", "25", "0.25", "2500"]
    p = cli("--json", "--text", "100%", "--text", "nope"); assert p.returncode == 1
    obj = json.loads(p.stdout); assert obj["rows"][0]["fraction"] == 1 and obj["summary"]["bad"] == 1
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "in.txt"; f.write_text("# h\n45%\n\nbad\n")
        p = cli(f); assert p.returncode == 1 and [r[0] for r in rows_of(p.stdout)[1:]] == ["45%", "bad"]
        p = cli("-", inp="10%\n"); assert p.returncode == 0 and "10%" in p.stdout
        for args in [(str(Path(td) / "missing.txt"),), ("--nope",), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    p = cli("--help"); assert p.returncode == 0
    print("PASS")
if __name__ == "__main__": main()
