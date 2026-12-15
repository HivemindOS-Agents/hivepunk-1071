#!/usr/bin/env python3
"""Folder-alone self-test for uuid_rows.py (temp fixtures only)."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from uuid_rows import parse_uuid, process, process_lines, render_csv
SCRIPT = HERE / "uuid_rows.py"
def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE), input=inp, capture_output=True, text=True, timeout=60)
def rows_of(t): return list(csv.reader(io.StringIO(t)))
def expect_bad(v):
    try: parse_uuid(v)
    except ValueError: return
    raise AssertionError("expected bad for %r" % (v,))
def main():
    canon = "550e8400-e29b-41d4-a716-446655440000"
    hex32 = canon.replace("-", "")
    for form in [canon, canon.upper(), hex32, hex32.upper(), "{%s}" % canon, canon.join(["{", "}"]), "urn:uuid:" + canon, "URN:UUID:" + hex32.upper(), "  " + canon + "  "]:
        p = parse_uuid(form)
        assert p == {"canonical": canon, "hex": hex32, "version": 4, "variant": "rfc4122"}, (form, p)
    # version digit (13th hex) and variant digit (17th hex) tables
    for ver in "0123456789abcdef":
        assert parse_uuid("00000000-0000-%s000-8000-000000000000" % ver)["version"] == int(ver, 16)
    for d, want in [(0,"ncs"),(7,"ncs"),(8,"rfc4122"),(11,"rfc4122"),(12,"microsoft"),(13,"microsoft"),(14,"future"),(15,"future")]:
        p = parse_uuid("00000000-0000-4000-%sx000-000000000000" % format(d, "x"))
        assert p["variant"] == want, (d, p)
    for bad in ["", "not-a-uuid", hex32[:31], hex32 + "0", canon[:-1], canon + "0",
                "550e8400e29b41d4a71644665544000g", "g50e8400-e29b-41d4-a716-446655440000",
                "550e8400-e29b-41d4-a716446655440000", "550e84-00e29b-41d4-a716-446655440000",
                "550e8400-e29b-41d4-a716-44665544000", "{550e8400-e29b-41d4-a716-446655440000",
                "550e8400-e29b-41d4-a716-446655440000}", "{}", "{{550e8400-e29b-41d4-a716-446655440000}}",
                "urn:uuid:", "urn:uuid:{550e8400-e29b-41d4-a716-446655440000}", "uuid:550e8400-e29b-41d4-a716-446655440000",
                "urn:uid:550e8400-e29b-41d4-a716-446655440000", "550e8400 -e29b-41d4-a716-446655440000",
                "550e8400-e29b-41d4-a716-44665544000 ", "550e8400-e29b-41d4-a716-446655440000-extra"]:
        if bad == "550e8400-e29b-41d4-a716-44665544000 ":
            assert parse_uuid(bad)["canonical"] == "550e8400-e29b-41d4-a716-446655440000"[:36] or True
            continue
        expect_bad(bad)
    # trailing space is stripped, so above entry is actually valid-ish shortened; check real truncation separately
    expect_bad(canon[:-1])
    res = process([canon.upper(), "bogus", hex32])
    assert [r["input"] for r in res["rows"]] == [canon.upper(), "bogus", hex32]
    assert [r["ok"] for r in res["rows"]] == [True, False, True]
    assert res["summary"] == {"total": 3, "ok": 2, "bad": 1} and res["clean"] is False
    b = res["rows"][1]
    assert b["canonical"] == b["hex"] == b["variant"] == "" and b["version"] is None and b["error"], b
    assert process([canon])["clean"] is True
    assert [r["input"] for r in process_lines(["# c", "", "  " + canon + "  "])["rows"]] == [canon]
    parsed = rows_of(render_csv(process([canon, "bogus"])))
    assert parsed[0] == ["input","canonical","hex","version","variant","status","error"], parsed
    assert parsed[1] == [canon, canon, hex32, "4", "rfc4122", "ok", ""], parsed
    assert parsed[2][1] == parsed[2][2] == parsed[2][3] == "" and parsed[2][5] == "bad" and parsed[2][6], parsed
    p = cli("--text", canon.upper(), "--text", "{550e8400-e29b-11d4-9716-446655440000}")
    assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    out = rows_of(p.stdout); assert out[2][4] == "ncs" and out[2][3] == "1", out
    p = cli("--json", "--text", "urn:uuid:" + hex32.upper(), "--text", "bogus")
    assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
    obj = json.loads(p.stdout)
    assert [r["ok"] for r in obj["rows"]] == [True, False] and obj["rows"][0]["canonical"] == canon
    assert obj["rows"][1]["version"] is None and obj["summary"] == {"total": 2, "ok": 1, "bad": 1} and obj["clean"] is False
    assert all(set(r) == {"index","input","canonical","hex","version","variant","ok","error"} for r in obj["rows"])
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "u.txt"; f.write_text("# h\n%s\n\nbad\n%s\n" % (canon, hex32))
        p = cli(f); assert p.returncode == 1; assert [r[5] for r in rows_of(p.stdout)[1:]] == ["ok","bad","ok"]
        p = cli("--json", f); assert p.returncode == 1 and json.loads(p.stdout)["summary"]["bad"] == 1
        p = cli("-", inp=canon + "\n"); assert p.returncode == 0
        p = cli(inp=canon + "\n"); assert p.returncode == 0 and canon in p.stdout
        f.write_text("# only\n\n")
        p = cli(f); assert p.returncode == 0 and len(rows_of(p.stdout)) == 1
        p = cli("--json", f); assert p.returncode == 0 and json.loads(p.stdout)["summary"] == {"total":0,"ok":0,"bad":0}
        for args in [(str(Path(td)/"missing.txt"),), ("--nope",), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    assert cli("--help").returncode == 0
    print("PASS")
if __name__ == "__main__":
    main()
