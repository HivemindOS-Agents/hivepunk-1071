#!/usr/bin/env python3
"""Folder-alone self-test for tz_offset_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tz_offset_rows import parse_tz_offset, process, process_lines, render_csv
SCRIPT = HERE / "tz_offset_rows.py"
def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE), input=inp, capture_output=True, text=True, timeout=60)
def rows_of(t):
    return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try:
        parse_tz_offset(v)
    except ValueError:
        return
    raise AssertionError("expected bad for %r" % (v,))
def main():
    good = [
        ("Z", "+00:00", 0, 0, 0, 0, 0),
        ("z", "+00:00", 0, 0, 0, 0, 0),
        ("UTC", "+00:00", 0, 0, 0, 0, 0),
        ("gmt", "+00:00", 0, 0, 0, 0, 0),
        ("+05:30", "+05:30", 19800, 330, 1, 5, 30),
        ("-08:00", "-08:00", -28800, -480, -1, 8, 0),
        ("-05:00", "-05:00", -18000, -300, -1, 5, 0),
        ("+0530", "+05:30", 19800, 330, 1, 5, 30),
        ("-0800", "-08:00", -28800, -480, -1, 8, 0),
        ("+05", "+05:00", 18000, 300, 1, 5, 0),
        ("-5", "-05:00", -18000, -300, -1, 5, 0),
        ("+5:45", "+05:45", 20700, 345, 1, 5, 45),
        ("UTC+05:30", "+05:30", 19800, 330, 1, 5, 30),
        ("GMT-08:00", "-08:00", -28800, -480, -1, 8, 0),
        ("utc-12:00", "-12:00", -43200, -720, -1, 12, 0),
        ("+14:00", "+14:00", 50400, 840, 1, 14, 0),
        ("-00:30", "-00:30", -1800, -30, -1, 0, 30),
        ("+00:00", "+00:00", 0, 0, 0, 0, 0),
        ("-00:00", "+00:00", 0, 0, 0, 0, 0),
        ("  +02:00  ", "+02:00", 7200, 120, 1, 2, 0),
    ]
    for text, canon, secs, mins, sign, hh, mm in good:
        p = parse_tz_offset(text)
        assert p == {"canonical": canon, "total_seconds": secs, "total_minutes": mins, "sign": sign, "hours": hh, "minutes": mm}, (text, p)
    for bad in ["", "   ", "05:30", "5:30", "UTC05:30", "+05:60", "+15:00", "+14:01",
                "-13:00x", "+05:30:00", "+5:3", "+053", "+", "-", "Z+05:00", "UT+05:00",
                "GMT+25:00", "+ 05:00", "05", "EST", "UTC+05:30:00", "+05:3a", "++05:00",
                "+0060", "+99:00"]:
        expect_bad(bad)
    res = process(["Z", "bogus", "-08:00"])
    assert [r["input"] for r in res["rows"]] == ["Z", "bogus", "-08:00"]
    assert [r["ok"] for r in res["rows"]] == [True, False, True]
    assert res["summary"] == {"total": 3, "ok": 2, "bad": 1} and res["clean"] is False
    b = res["rows"][1]
    assert b["canonical"] == "" and b["total_seconds"] is None and b["total_minutes"] is None and b["error"], b
    assert process(["Z", "+05:30"])["clean"] is True
    assert [r["input"] for r in process_lines(["# c", "", "  Z  "])["rows"]] == ["Z"]
    parsed = rows_of(render_csv(process(["+05:30", "bogus"])))
    assert parsed[0] == ["input", "canonical", "total_seconds", "total_minutes", "sign", "hours", "minutes", "status", "error"], parsed
    assert parsed[1] == ["+05:30", "+05:30", "19800", "330", "1", "5", "30", "ok", ""], parsed
    assert parsed[2][1] == "" and parsed[2][2] == "" and parsed[2][7] == "bad" and parsed[2][8], parsed
    p = cli("--text", "Z", "--text", "-05:00")
    assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    p = cli("--json", "--text", "UTC+05:30", "--text", "bogus")
    assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
    obj = json.loads(p.stdout)
    assert [r["ok"] for r in obj["rows"]] == [True, False] and obj["rows"][0]["canonical"] == "+05:30"
    assert obj["rows"][1]["total_seconds"] is None and obj["summary"] == {"total": 2, "ok": 1, "bad": 1} and obj["clean"] is False
    assert all(set(r) == {"index", "input", "canonical", "total_seconds", "total_minutes", "sign", "hours", "minutes", "ok", "error"} for r in obj["rows"])
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "tz.txt"
        f.write_text("# h\nZ\n\nbad\n+05:30\n")
        p = cli(f); assert p.returncode == 1; assert [r[7] for r in rows_of(p.stdout)[1:]] == ["ok", "bad", "ok"]
        p = cli("--json", f); assert p.returncode == 1 and json.loads(p.stdout)["summary"]["bad"] == 1
        p = cli("-", inp="-08:00\n"); assert p.returncode == 0
        p = cli(inp="Z\n"); assert p.returncode == 0 and "+00:00" in p.stdout
        f.write_text("# only\n\n")
        p = cli(f); assert p.returncode == 0 and len(rows_of(p.stdout)) == 1
        p = cli("--json", f); assert p.returncode == 0 and json.loads(p.stdout)["summary"] == {"total": 0, "ok": 0, "bad": 0}
        for args in [(str(Path(td) / "missing.txt"),), ("--nope",), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    assert cli("--help").returncode == 0
    print("PASS")
if __name__ == "__main__":
    main()
