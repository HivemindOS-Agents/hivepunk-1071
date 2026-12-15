#!/usr/bin/env python3
"""Folder-alone self-test for slugify_rows.py (temp fixtures only)."""
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from slugify_rows import process, render_csv, slugify  # noqa: E402

SCRIPT = HERE / "slugify_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def rows_of(text):
    return list(csv.reader(io.StringIO(text)))


def main():
    # Basic slugification.
    assert slugify("Hello World") == "hello-world"
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("  Multiple   Spacing  ") == "multiple-spacing"
    assert slugify("already-a-slug") == "already-a-slug"
    assert slugify("UPPER CASE 42") == "upper-case-42"
    assert slugify("under_score.dots/slashes\\back") == "under-score-dots-slashes-back"
    assert slugify("a--b---c") == "a-b-c"
    assert slugify("-leading and trailing-") == "leading-and-trailing"
    assert slugify("don't stop believin'") == "don-t-stop-believin"
    assert slugify("C++ & C#") == "c-c"
    # ASCII folding via unicodedata.
    assert slugify("Café Über") == "cafe-uber"
    assert slugify("naïve résumé") == "naive-resume"
    assert slugify("Æther") == "ther"  # no ASCII decomposition: dropped (documented)
    assert slugify("ﬁle") == "file"  # ligature NFKD-decomposes
    # Empty -> empty (function level).
    assert slugify("") == ""
    assert slugify("   ") == ""
    assert slugify("!!!") == ""
    assert slugify("---") == ""
    # --max-len truncation at hyphen boundary.
    assert slugify("hello-world-foo", max_len=50) == "hello-world-foo"
    assert slugify("hello-world-foo", max_len=15) == "hello-world-foo"
    assert slugify("hello-world-foo", max_len=11) == "hello-world"
    assert slugify("hello-world-foo", max_len=10) == "hello"
    assert slugify("hello-world-foo", max_len=6) == "hello"
    assert slugify("hello-world-foo", max_len=5) == "hello"
    assert slugify("hello-world-foo", max_len=4) == "hell"  # no hyphen within limit: hard cut
    assert slugify("abcdefghij", max_len=4) == "abcd"
    for n in (1, 5, 6, 10, 11, 14):
        s = slugify("hello-world-foo-bar", max_len=n)
        assert len(s) <= n and not s.endswith("-"), (n, s)
    for bad_len in (0, -1, 2.5, "5", True):
        try:
            slugify("hello", max_len=bad_len)
            raise AssertionError("should reject %r" % (bad_len,))
        except ValueError:
            pass
    # process(): blanks/comments skipped, order preserved, non-empty->empty slug is bad.
    res = process(["Hello World", "", "# comment", "!!!", "Café", "  spaced out  "])
    assert [r["input"] for r in res["rows"]] == ["Hello World", "!!!", "Café", "spaced out"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert [r["slug"] for r in res["rows"]] == ["hello-world", "", "cafe", "spaced-out"], res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    parsed = rows_of(render_csv(res))
    assert parsed[0] == ["input", "slug", "status", "error"], parsed
    assert parsed[1] == ["Hello World", "hello-world", "ok", ""], parsed
    assert parsed[2][2] == "bad" and parsed[2][1] == "", parsed
    res2 = process(["Hello World Foo"], max_len=11)
    assert res2["rows"][0]["slug"] == "hello-world", res2
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("Hello World\nCafé Über\nplain-42\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("Hello World\n!!!\nSecond Row\n")
        comma = Path(td) / "comma.txt"; comma.write_text("Hello, World\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert rows_of(p.stdout)[2] == ["Café Über", "cafe-uber", "ok", ""], p.stdout
        p = cli(str(comma)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert rows_of(p.stdout)[1] == ["Hello, World", "hello-world", "ok", ""], p.stdout
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert rows_of(p.stdout)[2][:3] == ["!!!", "", "bad"], p.stdout
        assert rows_of(p.stdout)[3] == ["Second Row", "second-row", "ok", ""], p.stdout
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][0]["slug"] == "hello-world" and obj["summary"] == {"total": 3, "ok": 2, "bad": 1}, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        # Args mode preserves order; --max-len applies there too.
        p = cli("--text", "Hello World", "--text", "Café", "--json")
        assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert [r["slug"] for r in json.loads(p.stdout)["rows"]] == ["hello-world", "cafe"], p.stdout
        p = cli("--text", "!!!"); assert p.returncode == 1, (p.returncode, p.stdout)
        p = cli("--max-len", "11", "--text", "hello-world-foo")
        assert p.returncode == 0 and rows_of(p.stdout)[1][1] == "hello-world", p.stdout
        p = cli("--max-len", "10", str(good)); assert p.returncode == 0 and rows_of(p.stdout)[1][1] == "hello", p.stdout
        p = cli("-", inp="Hello World\n"); assert p.returncode == 0 and rows_of(p.stdout)[1][1] == "hello-world", (p.returncode, p.stdout)
        p = cli(inp="!!!\n"); assert p.returncode == 1, (p.returncode, p.stdout)
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(empty)); assert p.returncode == 0 and rows_of(p.stdout) == [["input", "slug", "status", "error"]], p.stdout
        for args in [(str(Path(td) / "ghost"),), ("--nope",), ("a", "b"),
                     ("--max-len", "0", "--text", "hi"), ("--max-len", "-3"),
                     ("--max-len", "abc"), ("--max-len", "2.5")]:
            p = cli(*args); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
