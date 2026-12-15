#!/usr/bin/env python3
"""Folder-alone self-test for hex_color_rows.py (temp fixtures only)."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hex_color_rows import parse_hex_color, process, process_lines, render_csv  # noqa: E402

SCRIPT = HERE / "hex_color_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def bad(s):
    try:
        parse_hex_color(s)
        return False
    except ValueError:
        return True


def main():
    # #rgb shorthand: nibbles doubled, alpha 255, lowercase normalized.
    assert parse_hex_color("#f00") == {"normalized": "#ff0000", "r": 255, "g": 0, "b": 0, "a": 255, "has_alpha": False}
    assert parse_hex_color("#0F8") == {"normalized": "#00ff88", "r": 0, "g": 255, "b": 136, "a": 255, "has_alpha": False}
    assert parse_hex_color("#abc")["normalized"] == "#aabbcc"
    assert parse_hex_color("#000") == {"normalized": "#000000", "r": 0, "g": 0, "b": 0, "a": 255, "has_alpha": False}
    assert parse_hex_color("  #FFF  ")["normalized"] == "#ffffff"
    # #rrggbb.
    assert parse_hex_color("#ff0000") == {"normalized": "#ff0000", "r": 255, "g": 0, "b": 0, "a": 255, "has_alpha": False}
    assert parse_hex_color("#FF8800") == {"normalized": "#ff8800", "r": 255, "g": 136, "b": 0, "a": 255, "has_alpha": False}
    assert parse_hex_color("#1a2B3c") == {"normalized": "#1a2b3c", "r": 26, "g": 43, "b": 60, "a": 255, "has_alpha": False}
    # #rrggbbaa: alpha kept in normalized form.
    assert parse_hex_color("#ff000080") == {"normalized": "#ff000080", "r": 255, "g": 0, "b": 0, "a": 128, "has_alpha": True}
    assert parse_hex_color("#00000000")["a"] == 0
    assert parse_hex_color("#FFFFFFFF")["a"] == 255
    assert parse_hex_color("#12345678") == {"normalized": "#12345678", "r": 18, "g": 52, "b": 86, "a": 120, "has_alpha": True}
    # Invalid: missing '#', #rgba, wrong lengths, non-hex, empty, inner space.
    for s in ["", "   ", "ff0000", "f00", "#", "#f", "#ff", "#ffff", "#fffff",
              "#ff00000", "#ff0000000", "#ggg", "#ff00zz", "#12 3456", "##fff",
              "red", "#ff0000ff extra", "0xff0000", "#ff-000"]:
        assert bad(s), repr(s)
    # process(): order preserved, blanks skipped, bad rows nulled.
    res = process(["#f00", "", "#GGGGGG", "#00ff88", "  #12345678  "])
    assert [r["input"] for r in res["rows"]] == ["#f00", "#GGGGGG", "#00ff88", "#12345678"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert res["rows"][0] == {"index": 1, "input": "#f00", "normalized": "#ff0000", "r": 255, "g": 0, "b": 0, "a": 255, "ok": True, "error": ""}, res
    assert res["rows"][1]["ok"] is False and res["rows"][1]["r"] is None and res["rows"][1]["normalized"] == "" and res["rows"][1]["error"], res
    assert res["rows"][3]["a"] == 120, res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    # process_lines(): '#' lines are comments in file/stdin mode (documented).
    res2 = process_lines(["# a comment", "", "not-a-color"])
    assert [r["input"] for r in res2["rows"]] == ["not-a-color"] and res2["summary"]["bad"] == 1, res2
    parsed = rows_of(render_csv(res))
    assert parsed[0] == ["input", "normalized", "r", "g", "b", "a", "status", "error"], parsed
    assert parsed[1] == ["#f00", "#ff0000", "255", "0", "0", "255", "ok", ""], parsed
    assert parsed[2][6] == "bad" and parsed[2][2:6] == ["", "", "", ""], parsed
    assert parsed[4] == ["#12345678", "#12345678", "18", "52", "86", "120", "ok", ""], parsed
    with tempfile.TemporaryDirectory() as td:
        # File mode: '#...' lines are comments, so bare values show as bad rows.
        mixed = Path(td) / "mixed.txt"; mixed.write_text("# comment\nff0000\n\n")
        good = Path(td) / "good.txt"; good.write_text("\n# only comments\n")
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert rows_of(p.stdout)[1][6] == "bad", p.stdout
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][0]["ok"] is False and obj["summary"] == {"total": 1, "ok": 0, "bad": 1}, obj
        p = cli(str(good)); assert p.returncode == 0 and rows_of(p.stdout) == [["input", "normalized", "r", "g", "b", "a", "status", "error"]], p.stdout
        # --text mode is the way to convert real '#' colors; order preserved.
        p = cli("--text", "#f00", "--text", "#FF8800", "--text", "#ff000080")
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[1] == ["#f00", "#ff0000", "255", "0", "0", "255", "ok", ""], out
        assert out[2][1:6] == ["#ff8800", "255", "136", "0", "255"], out
        assert out[3][1:6] == ["#ff000080", "255", "0", "0", "128"], out
        p = cli("--json", "--text", "#f00", "--text", "bogus", "--text", "#000")
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert [r["normalized"] for r in obj["rows"]] == ["#ff0000", "", "#000000"], obj
        assert obj["rows"][1]["r"] is None and obj["summary"] == {"total": 3, "ok": 2, "bad": 1}, obj
        p = cli("--text", "#ffff"); assert p.returncode == 1, p.stdout  # #rgba unsupported
        p = cli("-", inp="# comment only via stdin\n"); assert p.returncode == 0, (p.returncode, p.stdout)
        p = cli(inp="bare\n"); assert p.returncode == 1 and rows_of(p.stdout)[1][6] == "bad", (p.returncode, p.stdout)
        for args in [(str(Path(td) / "ghost"),), ("--nope",), ("a", "b"), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
