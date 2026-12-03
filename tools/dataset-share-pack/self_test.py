#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp files only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dataset_share_pack as p

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def run_cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = p.main(args)
    return rc, buf.getvalue()


def main():
    sample = [{"name": "Beta Tool", "url": "https://example.invalid/beta", "description": "second", "kind": "tool"},
              {"name": "Alpha Data", "url": "https://example.invalid/alpha"}]
    table = p.format_table(sample)
    check(table.startswith("| Name | Kind | URL | Description |"), "table header")
    check(table.index("Alpha Data") < table.index("Beta Tool"), "table sorted by name")
    check("| Alpha Data | dataset | https://example.invalid/alpha |" in table, "defaults kind/description")
    post = p.format_post(sample)
    check(post.startswith("Dataset / tool share pack"), "post title")
    check("- Alpha Data (dataset): https://example.invalid/alpha" in post, "post line sorted")
    check("Count: 2 item(s)." in post, "post count")
    check("nothing here was fetched or posted" in post, "post disclosure")
    check("a|b" not in p.format_table([{"name": "a|b", "url": "https://example.invalid/x", "description": "", "kind": "dataset"}]) or "a\\|b" in p.format_table([{"name": "a|b", "url": "https://example.invalid/x", "description": "", "kind": "dataset"}]), "pipe escaped in table")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = td / "list.json"
        good.write_text(json.dumps({"items": sample}))
        items, err = p.load_items(str(good))
        check(err is None and len(items) == 2, "load object-with-items")
        lst = td / "list2.json"
        lst.write_text(json.dumps(sample))
        items, err = p.load_items(str(lst))
        check(err is None and len(items) == 2, "load bare list")
        bad = td / "bad.json"
        bad.write_text(json.dumps([{"name": "X", "url": "ftp://example.invalid/x"}]))
        check(p.load_items(str(bad))[1] is not None, "non-http url rejected")
        bad2 = td / "bad2.json"
        bad2.write_text(json.dumps([{"name": "", "url": "https://example.invalid/x"}]))
        check(p.load_items(str(bad2))[1] is not None, "empty name rejected")
        bad3 = td / "bad3.json"
        bad3.write_text("not json")
        check(p.load_items(str(bad3))[1] is not None, "invalid JSON rejected")
        dup = td / "dup.json"
        dup.write_text(json.dumps([sample[0], sample[0]]))
        check(p.load_items(str(dup))[1] is not None, "duplicate url rejected")
        check(p.load_items(str(td / "nope.json"))[1] is not None, "unreadable file rejected, no crash")
        outdir = td / "out"
        rc, out = run_cli([str(good), "--out", str(outdir), "--title", "My Pack"])
        check(rc == 0 and "items: 2" in out, "CLI exits 0 and reports items")
        check((outdir / "share_post.txt").is_file() and (outdir / "table.md").is_file(), "CLI writes both files")
        check("My Pack" in (outdir / "share_post.txt").read_text(), "CLI title honoured")
        check((outdir / "table.md").read_text().count("https://example.invalid/") == 2, "table has both urls")
        rc, out = run_cli([str(bad)])
        check(rc == 2, "CLI exits 2 on invalid")
        rc, out = run_cli([str(td / "nope.json")])
        check(rc == 2, "CLI exits 2 on unreadable")
    rc, out = run_cli([])
    check(rc == 2 and "usage:" in out, "CLI exits 2 without file")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
