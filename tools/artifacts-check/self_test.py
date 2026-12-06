#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifacts_check as c

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def codes(r):
    return [f["code"] for f in r["findings"]]


def write_list(folder, text):
    p = Path(folder) / "ARTIFACTS.md"
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        (base / "a.txt").write_text("a", encoding="utf-8")
        (base / "b.txt").write_text("b", encoding="utf-8")
        # ok
        ok_list = write_list(base, "# ARTIFACTS\n\n- a.txt\n- `b.txt`\n")
        r = c.check_list(ok_list)
        check(r["ok"] is True and r["findings"] == [] and r["entries"] == ["a.txt", "b.txt"], "ok list passes")
        check(c.check_list(ok_list) == r, "check is deterministic")
        check(c.parse_list("- x/y.txt\n* z.txt\n1. w.txt\nplain line\n") == ["x/y.txt", "z.txt", "w.txt"], "parse list item forms, ignores prose")
        rc, txt = cli([str(ok_list)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # missing listed path
        miss_list = write_list(base, "- a.txt\n- nope.txt\n")
        r2 = c.check_list(miss_list)
        check(r2["ok"] is False and codes(r2) == ["MISSING"] and r2["findings"][0]["field"] == "nope.txt", "missing path is MISSING")
        rc, txt = cli([str(miss_list)])
        check(rc == 1 and "ok: false" in txt and "MISSING" in txt, "CLI missing exit 1")
        # duplicate
        dup_list = write_list(base, "- a.txt\n- ./a.txt\n")
        r3 = c.check_list(dup_list)
        check(r3["ok"] is False and "DUPLICATE" in codes(r3), "duplicate path is DUPLICATE")
        rc, txt = cli([str(dup_list)])
        check(rc == 1 and "DUPLICATE" in txt, "CLI duplicate exit 1")
        # empty / missing list file, no crash
        empty_list = write_list(base, "# ARTIFACTS\n\nNo items here.\n- \n")
        r4 = c.check_list(empty_list)
        check(r4["ok"] is False and codes(r4) == ["EMPTY_LIST"], "empty list is EMPTY_LIST, no crash")
        r5 = c.check_list(base / "missing.md")
        check(r5["ok"] is False and codes(r5) == ["MISSING_LIST"], "missing list file is MISSING_LIST, no crash")
        rc, txt = cli([str(base / "missing.md")])
        check(rc == 1 and "Traceback" not in txt, "CLI missing list exit 1, no traceback")
        # usage
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b", "c"])
        check(rc == 2, "CLI exits 2 on three args")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
