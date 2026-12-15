#!/usr/bin/env python3
"""Folder-alone self-test for semver_rows.py (temp fixtures only)."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from semver_rows import parse_semver, process, process_lines, render_csv  # noqa: E402

SCRIPT = HERE / "semver_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def bad(s):
    try:
        parse_semver(s)
        return False
    except ValueError:
        return True


def main():
    # Plain core versions, incl. zeros and multi-digit numbers.
    assert parse_semver("0.0.0") == {"normalized": "0.0.0", "major": 0, "minor": 0, "patch": 0, "prerelease": "", "build": ""}
    assert parse_semver("1.2.3") == {"normalized": "1.2.3", "major": 1, "minor": 2, "patch": 3, "prerelease": "", "build": ""}
    assert parse_semver("10.20.300")["major"] == 10
    assert parse_semver("  1.2.3  ")["normalized"] == "1.2.3"
    # Optional leading v / V is dropped in normalized form.
    assert parse_semver("v1.2.3")["normalized"] == "1.2.3"
    assert parse_semver("V1.2.3")["normalized"] == "1.2.3"
    assert parse_semver("v0.0.4")["patch"] == 4
    # Prerelease: dotted identifiers, hyphens inside, numeric ids.
    p = parse_semver("1.0.0-alpha")
    assert p["prerelease"] == "alpha" and p["normalized"] == "1.0.0-alpha" and p["build"] == "", p
    assert parse_semver("1.0.0-alpha.1")["prerelease"] == "alpha.1"
    assert parse_semver("1.0.0-0.3.7")["prerelease"] == "0.3.7"
    assert parse_semver("1.0.0-x-y-z.-")["prerelease"] == "x-y-z.-"  # '-' alone is a valid identifier
    assert parse_semver("1.0.0-alpha-beta")["prerelease"] == "alpha-beta"
    assert parse_semver("1.0.0-01a")["prerelease"] == "01a"  # alphanumeric: leading zero ok
    assert parse_semver("v2.0.0-rc.1")["normalized"] == "2.0.0-rc.1"
    # Build metadata: leading zeros allowed, kept in normalized form.
    p = parse_semver("1.0.0+build.1")
    assert p["build"] == "build.1" and p["prerelease"] == "" and p["normalized"] == "1.0.0+build.1", p
    assert parse_semver("1.0.0+001")["build"] == "001"
    assert parse_semver("1.0.0-alpha+001") == {"normalized": "1.0.0-alpha+001", "major": 1, "minor": 0, "patch": 0, "prerelease": "alpha", "build": "001"}
    assert parse_semver("v1.2.3-rc.1+build.5")["normalized"] == "1.2.3-rc.1+build.5"
    # Invalid: shape, leading zeros, empty parts, bad characters.
    for s in ["", "   ", "v", "V", "1", "1.2", "1.2.3.4", "1.2.x", "x.2.3", "1..3",
              "01.2.3", "1.02.3", "1.2.03", "v01.2.3", "-1.2.3", "1.-2.3", "1.2.-3",
              "1.2.3-", "1.2.3+", "1.2.3-+build", "1.2.3-alpha+", "1.2.3-alpha..1",
              "1.2.3-.alpha", "1.2.3-alpha.", "1.2.3-01", "1.2.3-00", "1.2.3-alpha.01",
              "1.2.3+build..1", "1.2.3+.build", "1.2.3+build.", "1.2.3+build+more",
              "1.2.3-alpha_beta", "1.2.3-alpha/beta", "1.2.3 alpha", "=1.2.3", "vv1.2.3",
              "v 1.2.3", "1.2.3 ", "1_0.2.3", ".1.2.3", "1.2.3-alpha..", "ver1.2.3"]:
        # Note: trailing-space input is stripped by parse_semver, so drop it from bad list.
        if s == "1.2.3 ":
            assert not bad(s), repr(s)
            continue
        assert bad(s), repr(s)
    # process(): order preserved, blanks skipped, bad rows nulled.
    res = process(["v1.2.3", "", "1.2", "1.0.0-alpha+001", "  2.0.0  "])
    assert [r["input"] for r in res["rows"]] == ["v1.2.3", "1.2", "1.0.0-alpha+001", "2.0.0"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert res["rows"][0] == {"index": 1, "input": "v1.2.3", "normalized": "1.2.3", "major": 1, "minor": 2, "patch": 3, "prerelease": "", "build": "", "ok": True, "error": ""}, res
    assert res["rows"][1]["ok"] is False and res["rows"][1]["major"] is None and res["rows"][1]["normalized"] == "" and res["rows"][1]["error"], res
    assert res["rows"][2]["prerelease"] == "alpha" and res["rows"][2]["build"] == "001", res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    res2 = process_lines(["# comment", "", "1.2.3"])
    assert [r["input"] for r in res2["rows"]] == ["1.2.3"], res2
    parsed = rows_of(render_csv(res))
    assert parsed[0] == ["input", "normalized", "major", "minor", "patch", "prerelease", "build", "status", "error"], parsed
    assert parsed[1] == ["v1.2.3", "1.2.3", "1", "2", "3", "", "", "ok", ""], parsed
    assert parsed[2][7] == "bad" and parsed[2][1:7] == ["", "", "", "", "", ""], parsed
    assert parsed[3] == ["1.0.0-alpha+001", "1.0.0-alpha+001", "1", "0", "0", "alpha", "001", "ok", ""], parsed
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("v1.2.3\n1.0.0-alpha.1+build.5\n0.0.0\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("1.2.3\n1.2\n2.0.0\n")
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[1][1:8] == ["1.2.3", "1", "2", "3", "", "", "ok"], out
        assert out[2][1:8] == ["1.0.0-alpha.1+build.5", "1", "0", "0", "alpha.1", "build.5", "ok"], out
        assert out[3][1] == "0.0.0", out
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[2][7] == "bad" and out[3] == ["2.0.0", "2.0.0", "2", "0", "0", "", "", "ok", ""], out
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert [r["normalized"] for r in obj["rows"]] == ["1.2.3", "", "2.0.0"], obj
        assert obj["rows"][1]["major"] is None and obj["summary"] == {"total": 3, "ok": 2, "bad": 1}, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        p = cli("--text", "v1.2.3-rc.1+build", "--text", "3.2.1")
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        out = rows_of(p.stdout)
        assert out[1][1:3] == ["1.2.3-rc.1+build", "1"] and out[2][1] == "3.2.1", out
        p = cli("--json", "--text", "01.2.3", "--text", "1.0.0")
        assert p.returncode == 1 and [r["ok"] for r in json.loads(p.stdout)["rows"]] == [False, True], p.stdout
        p = cli("-", inp="v1.0.0\n1.0.0-01\n"); assert p.returncode == 1, (p.returncode, p.stdout)
        out = rows_of(p.stdout)
        assert out[1][1] == "1.0.0" and out[2][7] == "bad", out
        p = cli(inp="# comment\n1.2.3\n"); assert p.returncode == 0 and len(rows_of(p.stdout)) == 2, (p.returncode, p.stdout)
        p = cli(str(empty)); assert p.returncode == 0 and rows_of(p.stdout) == [["input", "normalized", "major", "minor", "patch", "prerelease", "build", "status", "error"]], p.stdout
        for args in [(str(Path(td) / "ghost"),), ("--nope",), ("a", "b"), ("--text",)]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
