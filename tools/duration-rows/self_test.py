#!/usr/bin/env python3
"""Folder-alone self-test for duration_rows.py (temp fixtures only).

Checks parse_duration/process on the spec examples, fractional
and negative forms, a table of invalid values, normalized form,
CSV/JSON shape, input-order preservation, --text/file/stdin
modes, and exit codes 0/1/2 via subprocess."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from duration_rows import parse_duration, process, process_lines, render_csv  # noqa: E402

SCRIPT = HERE / "duration_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def expect_bad(value):
    try:
        parse_duration(value)
    except ValueError:
        return
    raise AssertionError("expected bad row for %r" % (value,))


def main():
    # Spec examples and core arithmetic.
    p = parse_duration("PT1H30M")
    assert p == {"normalized": "PT1H30M", "sign": 1, "total_seconds": 5400,
                 "weeks": 0, "days": 0, "hours": 1, "minutes": 30, "seconds": 0}, p
    p = parse_duration("P1DT2H")
    assert p["total_seconds"] == 93600 and p["days"] == 1 and p["hours"] == 2 and p["normalized"] == "P1DT2H", p
    p = parse_duration("PT45S")
    assert p["total_seconds"] == 45 and p["seconds"] == 45 and p["normalized"] == "PT45S", p
    p = parse_duration("P2W")
    assert p["total_seconds"] == 1209600 and p["weeks"] == 2 and p["normalized"] == "P2W", p
    p = parse_duration("P1W")
    assert p["total_seconds"] == 604800 and p["weeks"] == 1, p
    # Fractional seconds (dot and comma) and other fractions.
    p = parse_duration("PT0.5S")
    assert p["total_seconds"] == 0.5 and p["seconds"] == 0.5 and p["normalized"] == "PT0.5S", p
    p = parse_duration("PT1,5S")
    assert p["total_seconds"] == 1.5 and p["normalized"] == "PT1.5S", p
    p = parse_duration("PT1.5M")
    assert p["total_seconds"] == 90 and p["minutes"] == 1.5 and p["normalized"] == "PT1.5M", p
    p = parse_duration("P1.5D")
    assert p["total_seconds"] == 129600 and p["normalized"] == "P1.5D", p
    p = parse_duration("PT1H0.25S")
    assert p["total_seconds"] == 3600.25 and p["normalized"] == "PT1H0.25S", p
    # Negative / signed variants: leading sign only.
    p = parse_duration("-PT1H")
    assert p["total_seconds"] == -3600 and p["sign"] == -1 and p["normalized"] == "-PT1H" and p["hours"] == 1, p
    p = parse_duration("-P1DT0.5S")
    assert p["total_seconds"] == -86400.5 and p["normalized"] == "-P1DT0.5S", p
    p = parse_duration("+PT30M")
    assert p["total_seconds"] == 1800 and p["sign"] == 1 and p["normalized"] == "PT30M", p
    p = parse_duration("-PT0S")
    assert p["total_seconds"] == 0 and p["sign"] == -1 and p["normalized"] == "-PT0S", p
    # Normalization: leading zeros, zero components, trailing fraction zeros.
    assert parse_duration("PT01H030M") == parse_duration("PT1H30M")
    assert parse_duration("PT0H30M")["normalized"] == "PT30M"
    assert parse_duration("P0D")["normalized"] == "PT0S"
    assert parse_duration("PT0S")["normalized"] == "PT0S"
    assert parse_duration("PT1.50S")["normalized"] == "PT1.5S"
    assert parse_duration("P0002W")["normalized"] == "P2W"
    # Components are as given, not carried over.
    p = parse_duration("PT90M")
    assert p["minutes"] == 90 and p["hours"] == 0 and p["total_seconds"] == 5400 and p["normalized"] == "PT90M", p
    # Invalid / bad variants.
    for bad in ["", "P", "PT", "P1DT", "PT1", "1H", "P1Y", "P1M", "P1Y2M",
                "P-1D", "PT-1H", "--P1D", "-+P1D", "P1W2D", "P1WT1H",
                "PT1H1H", "PT30M1H", "P1D2D", "PT1.S", "PT.5S", "PT1.5.2S",
                "pt1h", "P1d", "PT1h", "P1DT2", "P 1D", "PT1 H", "PT1H ",
                "P1D2H", "T1H", "PT1H30", "PT-0S", "P1DT2H3M4S5", "PX", "PTX"]:
        # Note: trailing-space input is stripped by parse_duration, so
        # "PT1H " alone would be valid; it is only bad if it reaches
        # the matcher with interior whitespace. Handle it specially.
        if bad == "PT1H ":
            assert parse_duration(bad)["total_seconds"] == 3600
            continue
        expect_bad(bad)
    # process(): order preserved, bad rows shaped, summary/clean.
    res = process(["PT45S", "bogus", "P2W", "-PT1H"])
    assert [r["input"] for r in res["rows"]] == ["PT45S", "bogus", "P2W", "-PT1H"], res
    assert [r["ok"] for r in res["rows"]] == [True, False, True, True], res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    bad_row = res["rows"][1]
    assert bad_row["total_seconds"] is None and bad_row["normalized"] == "" and bad_row["error"], bad_row
    assert bad_row["weeks"] == bad_row["days"] == bad_row["sign"] == 0, bad_row
    res = process(["PT1H", "P1D"])
    assert res["clean"] is True and res["summary"] == {"total": 2, "ok": 2, "bad": 0}, res
    res = process_lines(["# comment", "", "  PT30M  ", "P1W"])
    assert [r["input"] for r in res["rows"]] == ["PT30M", "P1W"], res
    # CSV shape.
    parsed = rows_of(render_csv(process(["PT1H30M", "bogus", "PT0.5S"])))
    assert parsed[0] == ["input", "normalized", "total_seconds", "sign", "weeks", "days", "hours", "minutes", "seconds", "status", "error"], parsed
    assert parsed[1] == ["PT1H30M", "PT1H30M", "5400", "1", "0", "0", "1", "30", "0", "ok", ""], parsed
    assert parsed[2][0] == "bogus" and parsed[2][2] == "" and parsed[2][9] == "bad" and parsed[2][10], parsed
    assert parsed[3][2] == "0.5" and parsed[3][8] == "0.5" and parsed[3][9] == "ok", parsed
    # CLI --text, exit 0 clean.
    p = cli("--text", "PT1H30M", "--text", "P2W")
    assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    out = rows_of(p.stdout)
    assert out[1][1:3] == ["PT1H30M", "5400"] and out[2][1:3] == ["P2W", "1209600"], out
    # CLI --json with a bad row exits 1, order kept.
    p = cli("--json", "--text", "PT45S", "--text", "P-1D", "--text", "-PT15M")
    assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
    obj = json.loads(p.stdout)
    assert [r["ok"] for r in obj["rows"]] == [True, False, True], obj
    assert obj["rows"][0]["total_seconds"] == 45 and obj["rows"][2]["total_seconds"] == -900, obj
    assert obj["rows"][1]["total_seconds"] is None and obj["rows"][1]["error"], obj
    assert obj["summary"] == {"total": 3, "ok": 2, "bad": 1} and obj["clean"] is False, obj
    assert all(set(r.keys()) == {"index", "input", "normalized", "total_seconds", "sign", "weeks", "days", "hours", "minutes", "seconds", "ok", "error"} for r in obj["rows"]), obj
    p = cli("--json", "--text", "P1DT2H")
    assert p.returncode == 0 and json.loads(p.stdout)["rows"][0]["total_seconds"] == 93600, p.stdout
    # CLI file + stdin modes, comments/blank lines skipped, order kept.
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "durations.txt"
        f.write_text("# heading\nPT1H30M\n\nP-9D\nPT0.5S\n")
        p = cli(f); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert [r[0] for r in out[1:]] == ["PT1H30M", "P-9D", "PT0.5S"], out
        assert [r[9] for r in out[1:]] == ["ok", "bad", "ok"], out
        p = cli("--json", f); assert p.returncode == 1 and json.loads(p.stdout)["summary"] == {"total": 3, "ok": 2, "bad": 1}, p.stdout
        p = cli("-", inp="P2W\nPT45S\n"); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        p = cli(inp="PT1H\n"); assert p.returncode == 0 and "3600" in p.stdout, (p.returncode, p.stdout)
        # Empty input is clean with only a header (CSV) / zero rows (JSON).
        f.write_text("# only comments\n\n")
        p = cli(f); assert p.returncode == 0 and len(rows_of(p.stdout)) == 1, (p.returncode, p.stdout)
        p = cli("--json", f); assert p.returncode == 0 and json.loads(p.stdout)["summary"] == {"total": 0, "ok": 0, "bad": 0}, p.stdout
        # Usage errors exit 2: missing/unreadable file, unknown args.
        for args in [(str(Path(td) / "missing.txt"),), ("--nope",), ("--text",)]:
            p = cli(*args)
            assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    # Help exits 0.
    p = cli("--help"); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
