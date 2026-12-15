#!/usr/bin/env python3
"""Folder-alone self-test for byte_size_rows.py (temp fixtures only)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from byte_size_rows import format_byte_size, parse_byte_size, process, render_csv  # noqa: E402

SCRIPT = HERE / "byte_size_rows.py"


def cli(*args, inp=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(HERE),
                          input=inp, capture_output=True, text=True, timeout=60)


def bad(s):
    try:
        parse_byte_size(s)
    except ValueError:
        return True
    return False


def main():
    # Plain integers/decimals and B.
    assert parse_byte_size("0") == 0
    assert parse_byte_size("42") == 42
    assert parse_byte_size("1024") == 1024
    assert parse_byte_size("512 B") == 512
    assert parse_byte_size("512B") == 512
    assert parse_byte_size("1.5") == 2  # halves round up
    assert parse_byte_size("+7") == 7
    # Binary KiB/MiB/GiB (and larger) vs decimal KB/MB/GB.
    assert parse_byte_size("1 KiB") == 1024
    assert parse_byte_size("1 KB") == 1000
    assert parse_byte_size("1.5 KiB") == 1536
    assert parse_byte_size("1.5 KB") == 1500
    assert parse_byte_size("2MiB") == 2 * 1024 ** 2
    assert parse_byte_size("2 MB") == 2 * 1000 ** 2
    assert parse_byte_size("1 GiB") == 1024 ** 3
    assert parse_byte_size("1 GB") == 1000 ** 3
    assert parse_byte_size("0.5 GiB") == 536870912
    assert parse_byte_size("1 TiB") == 1024 ** 4
    assert parse_byte_size("1 TB") == 1000 ** 4
    assert parse_byte_size("1 kib") == 1024  # case-insensitive unit
    assert parse_byte_size("  3 meb".replace("meb", "MiB") + "  ") == 3 * 1024 ** 2
    assert parse_byte_size("1.1 KiB") == 1126  # 1126.4 rounds down
    assert parse_byte_size("1.0005 KB") == 1001  # 1000.5 rounds up
    for s in ["", "KB", "1.2.3KB", "1 XB", "-1KB", "-5", "1e3KB", "1,024",
              "1 KB extra", "hello", "1.5.2", ".5KB", "1.KB", "12 KBs", "1_000"]:
        assert bad(s), s
    # Formatting.
    assert format_byte_size(0) == "0 B"
    assert format_byte_size(512) == "512 B"
    assert format_byte_size(1023) == "1023 B"
    assert format_byte_size(1024) == "1 KiB"
    assert format_byte_size(1536) == "1.5 KiB"
    assert format_byte_size(1048576) == "1 MiB"
    assert format_byte_size(1572864) == "1.5 MiB"
    assert format_byte_size(1073741824) == "1 GiB"
    for n in (0, 512, 1024, 1536, 1048576, 1073741824):
        assert parse_byte_size(format_byte_size(n)) == n, n
    for bad_n in (-1, 1.5, "1024", True, None):
        try:
            format_byte_size(bad_n)
            raise AssertionError("should reject %r" % (bad_n,))
        except ValueError:
            pass
    # process(): blanks/comments skipped, input order preserved, bad counted.
    res = process(["1 KiB", "", "# comment", "bogus", "42", "  1.5 KB  "])
    assert [r["input"] for r in res["rows"]] == ["1 KiB", "bogus", "42", "1.5 KB"], res
    assert [r["index"] for r in res["rows"]] == [1, 2, 3, 4], res
    assert [r["bytes"] for r in res["rows"]] == [1024, None, 42, 1500], res
    assert res["summary"] == {"total": 4, "ok": 3, "bad": 1} and res["clean"] is False, res
    assert process([])["clean"] is True
    text = render_csv(res)
    assert text.splitlines()[0] == "input,bytes,status,error", text
    assert text.splitlines()[1] == "1 KiB,1024,ok,", text
    assert ",bad," in text.splitlines()[2], text
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.txt"; good.write_text("1 KiB\n1.5 KB\n42\n1 GiB\n")
        mixed = Path(td) / "mixed.txt"; mixed.write_text("1 KiB\nnope\n2 MB\n")
        p = cli(str(good)); assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
        assert "1 KiB,1024,ok," in p.stdout and "1 GiB,1073741824,ok," in p.stdout, p.stdout
        p = cli(str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert p.stdout.splitlines()[2].startswith("nope,"), p.stdout
        assert p.stdout.splitlines()[3] == "2 MB,2000000,ok,", p.stdout
        p = cli("--json", str(mixed)); assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj["rows"][2]["bytes"] == 2000000 and obj["summary"]["bad"] == 1, obj
        p = cli("--json", str(good)); assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, p.stdout
        p = cli("-", inp="10 B\n"); assert p.returncode == 0 and "10 B,10,ok," in p.stdout, (p.returncode, p.stdout)
        p = cli(inp="bad\n"); assert p.returncode == 1, (p.returncode, p.stdout)
        empty = Path(td) / "empty.txt"; empty.write_text("\n# only comments\n")
        p = cli(str(empty)); assert p.returncode == 0 and p.stdout.strip() == "input,bytes,status,error", p.stdout
        for args, inp in [((str(Path(td) / "ghost"),), None), (("--nope",), None), (("a", "b"), None)]:
            p = cli(*args, inp=inp); assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
    print("PASS")


if __name__ == "__main__":
    main()
