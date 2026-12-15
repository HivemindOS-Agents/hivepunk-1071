#!/usr/bin/env python3
"""Folder-alone self-test for duration_parse_rows.py (temp fixtures only)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from duration_parse_rows import parse_duration, process, render_csv  # noqa: E402

SCRIPT = HERE / "duration_parse_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def bad(s):
    try:
        parse_duration(s)
    except ValueError:
        return True
    return False


def main():
    assert parse_duration("P1DT2H30M") == 95400, parse_duration("P1DT2H30M")
    assert parse_duration("PT45S") == 45
    assert parse_duration("P3W") == 1814400
    assert parse_duration("P1W") == 604800
    assert parse_duration("P1D") == 86400
    assert parse_duration("PT2H") == 7200
    assert parse_duration("PT1M") == 60
    assert parse_duration("P0D") == 0
    assert parse_duration("PT0S") == 0
    assert parse_duration("-PT30S") == -30
    assert parse_duration("+P2D") == 172800
    assert parse_duration("PT1.5S") == 1.5
    assert parse_duration("PT1,5H") == 5400
    assert parse_duration("P1DT0H0M0.5S") == 86400.5
    assert parse_duration("PT26H") == 93600  # hours may exceed a day
    for s in ["", "P", "PT", "1D", "P1X", "PT1", "P1DT", "P1W2D", "P1WT1H",
              "PT1S2M", "PT1H1H", "P1.5DT1H", "PT-5S", "P-1D", "hello", "PT1.S",
              "P1D2H", "PT 5S", "P1M", "P1Y", "P1DT2H30Mjunk", "--P1D"]:
        assert bad(s), s
    # process(): blanks/comments skipped, input order preserved, bad counted.
    res = process(["PT45S", "", "# comment", "bad", "P3W", "  PT1H  "])
    assert [r["duration"] for r in res["rows"]] == ["PT45S", "bad", "P3W", "PT1H"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert res["rows"][0]["total_seconds"] == 45 and res["rows"][1]["total_seconds"] is None, res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    text = render_csv(res)
    assert text.splitlines()[0] == "duration,total_seconds,status,error", text
    assert "PT45S,45,ok," in text and "P3W,1814400,ok," in text, text
    assert ",bad," in text.splitlines()[2], text
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("P1DT2H30M\nPT45S\nP3W\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("PT45S\nnope\nP1W\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "P1DT2H30M,95400,ok," in p.stdout and "P3W,1814400,ok," in p.stdout, p.stdout
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert p.stdout.splitlines()[2].startswith("nope,"), p.stdout
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][2]["total_seconds"] == 604800 and obj["summary"]["bad"] == 1, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        p = cli("-", inp="PT10S\n"); assert p.returncode == 0 and "PT10S,10,ok," in p.stdout, (p.returncode, p.stdout)
        p = cli(inp="bad\n"); assert p.returncode == 1, (p.returncode, p.stdout)
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(empty)); assert p.returncode == 0 and p.stdout.strip() == "duration,total_seconds,status,error", p.stdout
        for args, inp in [((str(Path(td) / "ghost"),), None), (("--nope",), None), (("a", "b"), None)]:
            p = cli(*args, inp=inp); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
