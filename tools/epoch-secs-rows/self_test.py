#!/usr/bin/env python3
"""Folder-alone self-test for epoch_secs_rows.py (temp fixtures only)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from epoch_secs_rows import format_iso, parse_epoch_seconds, parse_iso8601_utc, process, render_csv  # noqa: E402

SCRIPT = HERE / "epoch_secs_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def bad(s, unit="auto"):
    try:
        parse_epoch_seconds(s, unit=unit)
    except ValueError:
        return True
    return False


def main():
    # Epoch seconds: integers, floats (truncated toward zero), signs.
    assert parse_epoch_seconds("0") == 0
    assert parse_epoch_seconds("1700000000") == 1700000000
    assert parse_epoch_seconds("1700000000.9") == 1700000000
    assert parse_epoch_seconds("-1") == -1
    assert parse_epoch_seconds("-1.9") == -1  # toward zero, not floor
    assert parse_epoch_seconds("+42") == 42
    assert parse_epoch_seconds("1700000000", unit="seconds") == 1700000000
    # Milliseconds via --unit milliseconds.
    assert parse_epoch_seconds("1700000000123", unit="milliseconds") == 1700000000
    assert parse_epoch_seconds("1700000000123.9", unit="milliseconds") == 1700000000
    assert parse_epoch_seconds("0", unit="milliseconds") == 0
    assert parse_epoch_seconds("-1500", unit="milliseconds") == -1
    assert parse_epoch_seconds("1999", unit="milliseconds") == 1
    # A millisecond value in auto/seconds mode stays seconds (documented).
    assert parse_epoch_seconds("1700000000123") == 1700000000123
    # ISO8601 UTC: Z and +00:00 forms, fractional truncation, space separator.
    assert parse_iso8601_utc("1970-01-01T00:00:00Z") == 0
    assert parse_iso8601_utc("2023-11-14T22:13:20Z") == 1700000000
    assert parse_iso8601_utc("2023-11-14T22:13:20+00:00") == 1700000000
    assert parse_iso8601_utc("2023-11-14T22:13:20.999Z") == 1700000000
    assert parse_iso8601_utc("1969-12-31T23:59:59Z") == -1
    assert parse_epoch_seconds("2023-11-14 22:13:20Z") == 1700000000
    assert parse_epoch_seconds("2023-11-14T22:13:20Z", unit="iso") == 1700000000
    assert parse_epoch_seconds("2023-11-14T22:13:20Z", unit="milliseconds") == 1700000000
    assert bad("1700000000", unit="iso")
    # To/from round-trips.
    assert format_iso(0) == "1970-01-01T00:00:00Z"
    assert format_iso(1700000000) == "2023-11-14T22:13:20Z"
    assert format_iso(-1) == "1969-12-31T23:59:59Z"
    for n in (0, -1, 1, 1700000000, 4102444800):
        assert parse_iso8601_utc(format_iso(n)) == n, n
    for bad_n in (1.5, "0", True, None, 10 ** 20):
        try:
            format_iso(bad_n)
            raise AssertionError("should reject %r" % (bad_n,))
        except ValueError:
            pass
    # Invalid values.
    for s in ["", "hello", "2023-11-14T22:13:20", "2023-11-14T22:13:20+01:00",
              "2023-11-14", "2023-13-01T00:00:00Z", "2023-02-30T00:00:00Z",
              "2023-11-14T25:00:00Z", "1e9", "1,700,000,000", "1700000000Z",
              "12:00", "--1", "1.2.3", ".5", "5.", "2023/11/14T22:13:20Z"]:
        assert bad(s), repr(s)
    # process(): blanks/comments skipped, order preserved, bad counted.
    res = process(["1700000000", "", "# comment", "bad", "1970-01-01T00:00:00Z", "  -1  "])
    assert [r["input"] for r in res["rows"]] == ["1700000000", "bad", "1970-01-01T00:00:00Z", "-1"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert res["rows"][0]["epoch_seconds"] == 1700000000 and res["rows"][0]["iso_utc"] == "2023-11-14T22:13:20Z", res
    assert res["rows"][1]["epoch_seconds"] is None and res["rows"][1]["iso_utc"] == "", res
    assert res["rows"][2]["epoch_seconds"] == 0, res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    text = render_csv(res)
    assert text.splitlines()[0] == "input,epoch_seconds,iso_utc,status,error", text
    assert text.splitlines()[1] == "1700000000,1700000000,2023-11-14T22:13:20Z,ok,", text
    assert ",bad," in text.splitlines()[2], text
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("1700000000\n2023-11-14T22:13:20+00:00\n0\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("1700000000\nnope\n-1\n")
        ms = Path(td) / "ms.txt"; ms.write_text("1700000000123\n1999\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "1700000000,1700000000,2023-11-14T22:13:20Z,ok," in p.stdout, p.stdout
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert p.stdout.splitlines()[2].startswith("nope,"), p.stdout
        assert p.stdout.splitlines()[3] == "-1,-1,1969-12-31T23:59:59Z,ok,", p.stdout
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][0]["iso_utc"] == "2023-11-14T22:13:20Z" and obj["summary"]["bad"] == 1, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        p = cli("--unit", "milliseconds", str(ms)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "1700000000123,1700000000,2023-11-14T22:13:20Z,ok," in p.stdout, p.stdout
        p = cli("--unit", "milliseconds", "--json", str(ms)); assert p.returncode == 0 and json.loads(p.stdout)["rows"][1]["epoch_seconds"] == 1, p.stdout
        p = cli("--unit", "iso", str(good)); assert p.returncode == 1, (p.returncode, p.stdout)
        p = cli("-", inp="0\n"); assert p.returncode == 0 and "0,0,1970-01-01T00:00:00Z,ok," in p.stdout, (p.returncode, p.stdout)
        p = cli(inp="bad\n"); assert p.returncode == 1, (p.returncode, p.stdout)
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(empty)); assert p.returncode == 0 and p.stdout.strip() == "input,epoch_seconds,iso_utc,status,error", p.stdout
        for args in [(str(Path(td) / "ghost"),), ("--nope",), ("a", "b"), ("--unit", "fortnights")]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
