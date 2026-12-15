#!/usr/bin/env python3
"""Folder-alone self-test for url_query_rows.py (temp fixtures only)."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from url_query_rows import extract_query, parse_query, process, process_lines, render_csv  # noqa: E402

SCRIPT = HERE / "url_query_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def bad(s):
    try:
        parse_query(s)
        return False
    except ValueError:
        return True


def main():
    # Bare query strings and full URLs.
    assert parse_query("a=1&b=2") == [("a", "1"), ("b", "2")]
    assert parse_query("https://example.com/path?x=1&y=2") == [("x", "1"), ("y", "2")]
    assert parse_query("?x=1") == [("x", "1")]
    assert extract_query("https://e.example/p?a=1#frag") == "a=1"
    assert extract_query("a=1?b=2") == "b=2"  # first '?' wins
    # Fragment stripping, including garbage after '#'.
    assert parse_query("https://e.example/p?a=1#section") == [("a", "1")]
    assert parse_query("a=1#frag%zz") == [("a", "1")]
    assert parse_query("a=1&b=2#x=9&c=3") == [("a", "1"), ("b", "2")]
    # Percent-decoding and '+' as space (keys and values).
    assert parse_query("q=hello+world") == [("q", "hello world")]
    assert parse_query("q=hello%20world") == [("q", "hello world")]
    assert parse_query("a%20b=c+d") == [("a b", "c d")]
    assert parse_query("sym=%2B%26%3D%25") == [("sym", "+&=%")]
    assert parse_query("path=%2Fusr%2Fbin") == [("path", "/usr/bin")]
    assert parse_query("name=caf%C3%A9") == [("name", "café")]
    assert parse_query("empty=%41%42") == [("empty", "AB")]
    assert parse_query("a=+b") == [("a", " b")]
    assert parse_query("a=%2Bb") == [("a", "+b")]
    # Repeated keys preserved in order.
    assert parse_query("a=1&a=2&b=3&a=4") == [("a", "1"), ("a", "2"), ("b", "3"), ("a", "4")]
    # Missing '=' -> empty value; empty key kept; split on first '=' only.
    assert parse_query("flag&x=1") == [("flag", ""), ("x", "1")]
    assert parse_query("flag") == [("flag", "")]
    assert parse_query("a=") == [("a", "")]
    assert parse_query("=v") == [("", "v")]
    assert parse_query("a=b=c=d") == [("a", "b=c=d")]
    # ';' is data; empty segments skipped.
    assert parse_query("a=1;b=2") == [("a", "1;b=2")]
    assert parse_query("a=1&&b=2&") == [("a", "1"), ("b", "2")]
    assert parse_query("  a=1  ") == [("a", "1")]
    # Invalid percent escapes / invalid UTF-8 / no pairs are bad.
    for s in ["a=%zz", "a=%G1", "a=%1", "a=%", "a=100%", "%zz=1", "a=%2",
              "a=%FF", "a=%C3%28", "", "?", "https://e.example/path",
              "https://e.example/path?", "?#frag", "&&", "a=ok&b=%zz"]:
        assert bad(s), repr(s)
    # process(): order, shared input index, one bad row per bad input.
    res = process(["a=1&a=2", "", "b=%zz", "c=3"])
    assert [(r["index"], r["key"], r["value"], r["ok"]) for r in res["rows"]] == [
        (1, "a", "1", True), (1, "a", "2", True), (2, "", "", False), (3, "c", "3", True)], res
    assert res["rows"][2]["error"] and res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    assert process(["a=1"]) ["summary"] == {"total": 1, "ok": 1, "bad": 0}
    # process_lines(): blanks and '#' comments skipped.
    res2 = process_lines(["# comment", "", "a=1"])
    assert [r["input"] for r in res2["rows"]] == ["a=1"], res2
    parsed = rows_of(render_csv(res))
    assert parsed[0] == ["input", "key", "value", "status", "error"], parsed
    assert parsed[1] == ["a=1&a=2", "a", "1", "ok", ""], parsed
    assert parsed[3][3] == "bad" and parsed[3][1:3] == ["", ""], parsed
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("https://e.example/p?q=a+b%26c#frag\na=1&a=2\nflag\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("a=1\nb=%zz\nc=3\n")
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[1][1:4] == ["q", "a b&c", "ok"], out
        assert out[2][1:3] == ["a", "1"] and out[3][1:3] == ["a", "2"], out
        assert out[4][1:4] == ["flag", "", "ok"], out
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[2][3] == "bad" and out[3] == ["c=3", "c", "3", "ok", ""], out
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert [r["key"] for r in obj["rows"]] == ["a", "", "c"], obj
        assert obj["rows"][1]["ok"] is False and obj["summary"] == {"total": 3, "ok": 2, "bad": 1}, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        # --text mode: order preserved, takes priority over path.
        p = cli("--text", "x=1+2", "--text", "https://e.example/?x=%41#y")
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[1][1:3] == ["x", "1 2"] and out[2][1:3] == ["x", "A"], out
        p = cli("--json", "--text", "a=%zz", "--text", "b=2")
        assert p.returncode == 1 and [r["ok"] for r in json.loads(p.stdout)["rows"]] == [False, True], p.stdout
        p = cli("-", inp="a=1&a=2\n"); assert p.returncode == 0 and len(rows_of(p.stdout)) == 3, (p.returncode, p.stdout)
        p = cli(inp="a=%1\n"); assert p.returncode == 1 and rows_of(p.stdout)[1][3] == "bad", (p.returncode, p.stdout)
        p = cli(str(empty)); assert p.returncode == 0 and rows_of(p.stdout) == [["input", "key", "value", "status", "error"]], p.stdout
        for args in [(str(Path(td) / "ghost"),), ("--nope",), ("a", "b"), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
